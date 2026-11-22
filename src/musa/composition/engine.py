"""Lightweight deterministic composition engine: playrate selection, bar-grid tiling, and mix."""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
import math
from pathlib import Path
import wave

from musa.mcp.arrangement import bars_to_seconds
from musa.mcp.contracts import McpRankedResult, McpRetrieveResponse
from musa.retrieval.contracts.models import Role

from .contracts import (
    ArrangementPlan,
    ClipPlacementOp,
    CompositionError,
    CompositionTimeline,
    SelectionMode,
    TrackMixOp,
)

DEFAULT_ROLE_MIX: dict[Role, tuple[float, float]] = {
    'drums': (0.0, 0.0),
    'bass': (-3.0, 0.0),
    'keys': (-2.0, -0.15),
    'lead': (-1.5, 0.15),
}

GRID_TOLERANCE_SEC = 1e-3
DEFAULT_RANK_WEIGHT = 0.25
DEFAULT_PLAYRATE_LAMBDA = 1.5


def probe_wav_duration_sec(path: Path) -> float:
    """Read audio duration in seconds from WAV headers without decoding full PCM."""
    resolved = Path(path)
    if not resolved.is_file():
        raise FileNotFoundError(f'audio file does not exist: {resolved}')
    try:
        import soundfile as sf  # type: ignore[import-untyped]

        info = sf.info(str(resolved))
        duration = float(info.duration)
    except Exception:
        with wave.open(str(resolved), 'rb') as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            if rate <= 0:
                raise ValueError(f'invalid WAV sample rate {rate} in {resolved}')
            duration = float(frames) / float(rate)

    if not math.isfinite(duration) or duration <= 0.0:
        raise ValueError(f'non-positive or non-finite duration ({duration}) in {resolved}')
    return duration


def compute_effective_playrate(
    source_bpm: float | None,
    project_bpm: float,
    *,
    match_tempo: bool = True,
) -> float:
    """Compute half/1x/2x playrate matching xDarkzx/Reaper-MCP load_loops."""
    if project_bpm <= 0 or not math.isfinite(project_bpm):
        raise ValueError('project_bpm must be finite and > 0')
    if not match_tempo or source_bpm is None:
        return 1.0
    if source_bpm <= 0 or not math.isfinite(source_bpm):
        raise ValueError('source_bpm must be finite and > 0 when provided')
    candidates = [float(project_bpm) / (float(source_bpm) * mult) for mult in (0.5, 1.0, 2.0)]
    return min(candidates, key=lambda ratio: (abs(ratio - 1.0), ratio))


def score_candidate(
    hit: McpRankedResult,
    project_bpm: float,
    *,
    rank_weight: float = DEFAULT_RANK_WEIGHT,
    lambda_rate: float = DEFAULT_PLAYRATE_LAMBDA,
) -> tuple[float, float]:
    """Return (score, effective_playrate) for playrate-distortion-aware selection."""
    playrate = compute_effective_playrate(hit.effective_bpm, project_bpm, match_tempo=True)
    rank_affinity = 1.0 / (1.0 + float(rank_weight) * float(hit.rank - 1))
    distortion_penalty = float(lambda_rate) * abs(math.log2(playrate))
    return rank_affinity - distortion_penalty, playrate


def select_candidate(
    hits: Sequence[McpRankedResult],
    project_bpm: float,
    *,
    selection_mode: SelectionMode = 'playrate_aware',
    rank_weight: float = DEFAULT_RANK_WEIGHT,
    lambda_rate: float = DEFAULT_PLAYRATE_LAMBDA,
    rank_override: int | None = None,
) -> tuple[McpRankedResult, float]:
    """Deterministically pick one candidate hit and its effective playrate."""
    if not hits:
        raise ValueError('cannot select candidate from empty hits')
    if rank_override is not None:
        if rank_override < 0 or rank_override >= len(hits):
            raise IndexError(f'rank_override {rank_override} out of range for {len(hits)} hit(s)')
        chosen = hits[rank_override]
        return chosen, compute_effective_playrate(chosen.effective_bpm, project_bpm, match_tempo=True)
    if selection_mode == 'top1':
        chosen = hits[0]
        return chosen, compute_effective_playrate(chosen.effective_bpm, project_bpm, match_tempo=True)
    if selection_mode != 'playrate_aware':
        raise ValueError(f'unsupported selection_mode: {selection_mode}')

    scored: list[tuple[float, int, str, McpRankedResult, float]] = []
    for hit in hits:
        score, playrate = score_candidate(
            hit,
            project_bpm,
            rank_weight=rank_weight,
            lambda_rate=lambda_rate,
        )
        scored.append((-score, hit.rank, hit.sample_id, hit, playrate))
    scored.sort(key=lambda item: (item[0], item[1], item[2]))
    _, _, _, best_hit, best_playrate = scored[0]
    return best_hit, best_playrate


def compose_timeline(
    plan: ArrangementPlan,
    role_responses: Mapping[str, McpRetrieveResponse],
    *,
    selection_mode: SelectionMode = 'playrate_aware',
    rank_overrides: Mapping[str, int] | None = None,
    rank_weight: float = DEFAULT_RANK_WEIGHT,
    lambda_rate: float = DEFAULT_PLAYRATE_LAMBDA,
    duration_probe: Callable[[Path], float] = probe_wav_duration_sec,
) -> CompositionTimeline:
    """Deterministically schedule selected loops across ArrangementPlan sections.

    Never relaxes empty retrieval results or fabricates placeholder audio: any missing
    role response, empty result list, missing WAV file, or invalid duration is recorded
    explicitly in CompositionTimeline.errors.
    """
    errors: list[CompositionError] = []
    selected_by_role: dict[Role, tuple[McpRankedResult, float, float]] = {}

    referenced_roles: set[Role] = {
        role for section in plan.sections for role in section.active_roles
    }

    # Resolve one selected loop + duration per referenced track role.
    for track in plan.tracks:
        role = track.role
        if role not in referenced_roles:
            continue
        response = role_responses.get(role)
        if response is None:
            errors.append(
                CompositionError(
                    role=role,
                    code='missing_role_response',
                    message=f'no retrieval response supplied for role {role!r}',
                )
            )
            continue
        if not response.results:
            errors.append(
                CompositionError(
                    role=role,
                    code='no_eligible_loops',
                    message=f'0 eligible loops returned for role {role!r} (strict constraints preserved)',
                )
            )
            continue

        override = (rank_overrides or {}).get(role)
        try:
            chosen, playrate = select_candidate(
                response.results,
                plan.project_bpm,
                selection_mode=selection_mode,
                rank_weight=rank_weight,
                lambda_rate=lambda_rate,
                rank_override=override,
            )
        except IndexError as exc:
            errors.append(
                CompositionError(
                    role=role,
                    code='no_eligible_loops',
                    message=str(exc),
                )
            )
            continue

        audio_path = Path(chosen.resolved_audio_path)
        if not audio_path.is_file():
            errors.append(
                CompositionError(
                    role=role,
                    code='missing_audio_file',
                    message=f'resolved WAV missing on disk: {chosen.resolved_audio_path}',
                )
            )
            continue
        try:
            raw_duration = float(duration_probe(audio_path))
            if not math.isfinite(raw_duration) or raw_duration <= 0.0:
                raise ValueError(f'non-positive duration {raw_duration}')
        except Exception as exc:
            errors.append(
                CompositionError(
                    role=role,
                    code='invalid_duration',
                    message=f'failed to probe WAV duration for {chosen.sample_id}: {exc}',
                )
            )
            continue

        selected_by_role[role] = (chosen, playrate, raw_duration)

    # Emit deterministic placements ordered by section start_bar then plan track order.
    track_order = {t.role: idx for idx, t in enumerate(plan.tracks)}
    ordered_sections = sorted(plan.sections, key=lambda s: (s.start_bar, s.end_bar, s.name))
    placements: list[ClipPlacementOp] = []

    for section in ordered_sections:
        position_sec = bars_to_seconds(
            section.start_bar,
            plan.project_bpm,
            beats_per_bar=plan.beats_per_bar,
        )
        section_len_sec = bars_to_seconds(
            section.length_bars,
            plan.project_bpm,
            beats_per_bar=plan.beats_per_bar,
        )
        ordered_roles = sorted(section.active_roles, key=lambda r: track_order[r])
        for role in ordered_roles:
            if role not in selected_by_role:
                continue
            track = plan.track_by_role(role)
            chosen, playrate, raw_duration = selected_by_role[role]
            stretched_len = raw_duration / playrate

            duplicate_count = 0
            trim_length_sec: float | None = None
            if stretched_len < section_len_sec - GRID_TOLERANCE_SEC:
                copies = math.floor((section_len_sec + GRID_TOLERANCE_SEC) / stretched_len)
                duplicate_count = max(0, copies - 1)
            elif stretched_len > section_len_sec + GRID_TOLERANCE_SEC:
                trim_length_sec = section_len_sec

            loop_entry = chosen.to_reaper_loop_entry(
                track_name=track.effective_track_name,
                position_sec=position_sec,
                match_tempo=True,
            )
            placements.append(
                ClipPlacementOp(
                    section_name=section.name,
                    role=role,
                    track_name=track.effective_track_name,
                    sample_id=chosen.sample_id,
                    retrieval_rank=chosen.rank,
                    loop_entry=loop_entry,
                    raw_duration_sec=raw_duration,
                    effective_playrate=playrate,
                    stretched_duration_sec=stretched_len,
                    duplicate_count=duplicate_count,
                    trim_length_sec=trim_length_sec,
                )
            )

    # Emit deterministic mix ops for every track that has at least one placement.
    placed_roles = {op.role for op in placements}
    mix_ops: list[TrackMixOp] = []
    for track in plan.tracks:
        if track.role not in placed_roles:
            continue
        default_vol, default_pan = DEFAULT_ROLE_MIX[track.role]
        mix_ops.append(
            TrackMixOp(
                track_name=track.effective_track_name,
                role=track.role,
                volume_db=track.volume_db if track.volume_db is not None else default_vol,
                pan=track.pan if track.pan is not None else default_pan,
            )
        )

    return CompositionTimeline(
        selection_mode=selection_mode,
        project_bpm=plan.project_bpm,
        beats_per_bar=plan.beats_per_bar,
        total_bars=plan.total_bars,
        placements=placements,
        mix_ops=mix_ops,
        errors=errors,
    )
