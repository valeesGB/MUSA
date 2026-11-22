"""Deterministic arrangement handoff and portable MCP client config helpers."""
from __future__ import annotations

import json
from pathlib import Path
import re
from typing import TYPE_CHECKING, Any, Mapping

from .contracts import McpRetrieveResponse, ReaperLoopEntry

if TYPE_CHECKING:
    from musa.composition.contracts import CompositionTimeline

_PLACEHOLDER_RE = re.compile(r'\$\{([A-Z0-9_]+)\}')


def bars_to_seconds(
    bar_index: float,
    project_bpm: float,
    *,
    beats_per_bar: int = 4,
) -> float:
    """Convert a zero-based bar offset to timeline seconds."""
    if bar_index < 0:
        raise ValueError('bar_index must be >= 0')
    if project_bpm <= 0:
        raise ValueError('project_bpm must be > 0')
    if beats_per_bar <= 0:
        raise ValueError('beats_per_bar must be > 0')
    return float(bar_index) * float(beats_per_bar) * 60.0 / float(project_bpm)


def build_load_loops_plan(
    role_responses: Mapping[str, McpRetrieveResponse],
    *,
    project_bpm: float,
    start_bars: Mapping[str, float] | None = None,
    rank_indices: Mapping[str, int] | None = None,
    beats_per_bar: int = 4,
    match_tempo: bool = True,
) -> tuple[list[ReaperLoopEntry], list[dict[str, str]]]:
    """Map multi-role MUSA retrieval responses to xDarkzx load_loops entries.

    Never relaxes empty retrieval results: any role with no eligible hits (or
    whose chosen rank is out of range or missing on disk) is recorded in the
    returned error list instead of fabricating a loop entry.
    """
    if project_bpm <= 0:
        raise ValueError('project_bpm must be > 0')
    entries: list[ReaperLoopEntry] = []
    errors: list[dict[str, str]] = []
    for role, response in role_responses.items():
        idx = (rank_indices or {}).get(role, 0)
        if idx < 0:
            raise ValueError(f'rank index for {role} must be >= 0')
        if not response.results:
            errors.append({
                'role': role,
                'error': 'no eligible loops returned (strict constraints preserved)',
            })
            continue
        if idx >= len(response.results):
            errors.append({
                'role': role,
                'error': f'requested rank index {idx} unavailable ({len(response.results)} hit(s))',
            })
            continue
        hit = response.results[idx]
        if not Path(hit.resolved_audio_path).is_file():
            errors.append({
                'role': role,
                'error': f'resolved WAV missing on disk: {hit.resolved_audio_path}',
            })
            continue
        bar = (start_bars or {}).get(role, 0.0)
        pos_sec = bars_to_seconds(bar, project_bpm, beats_per_bar=beats_per_bar)
        entries.append(
            hit.to_reaper_loop_entry(
                track_name=role,
                position_sec=pos_sec,
                match_tempo=match_tempo,
            )
        )
    return entries, errors


def timeline_to_load_loops_payload(timeline: CompositionTimeline) -> list[dict[str, Any]]:
    """Serialize a CompositionTimeline's placements into xDarkzx load_loops JSON entries."""
    return [op.loop_entry.model_dump(mode='json') for op in timeline.placements]


def render_client_config(
    template_path: Path,
    variables: Mapping[str, str],
) -> dict:
    """Substitute ${VAR} placeholders in an MCP client config template."""
    raw = template_path.read_text(encoding='utf-8')
    missing: set[str] = set()

    def _replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in variables or not str(variables[name]).strip():
            missing.add(name)
            return match.group(0)
        return str(variables[name])

    rendered = _PLACEHOLDER_RE.sub(_replace, raw)
    if missing:
        raise ValueError(f'missing template variables: {sorted(missing)}')
    return json.loads(rendered)
