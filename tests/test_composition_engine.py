"""Offline unit tests for RM-009 lightweight deterministic Composition Engine."""
from __future__ import annotations

import math
from pathlib import Path
import wave

import numpy as np
import pytest
import soundfile as sf
from test_clap import sample

from musa.composition import (
    ArrangementPlan,
    DEFAULT_ROLE_MIX,
    compose_timeline,
    compute_effective_playrate,
    probe_wav_duration_sec,
    select_candidate,
)
from musa.mcp import (
    McpRankedResult,
    McpRetrieveResponse,
    timeline_to_load_loops_payload,
)
from musa.retrieval.contracts import AggregateDiagnostic, Observation, Query, Tempo


def _write_wav(path: Path, duration_sec: float, sr: int = 48000, *, pcm16: bool = False) -> Path:
    n_frames = int(round(duration_sec * sr))
    if pcm16:
        with wave.open(str(path), 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(b'\x00\x00' * n_frames)
    else:
        sf.write(path, np.zeros(n_frames, dtype=np.float32), sr, subtype='FLOAT')
    return path


def _make_hit(
    wav_path: Path,
    sound_id: int,
    role: str,
    *,
    rank: int,
    bpm: float | None,
    fused_score: float = 0.032,
) -> McpRankedResult:
    s = sample(wav_path, sound_id, role).model_dump()
    s['memberships'][0]['bpm'] = bpm
    membership = s['memberships'][0]
    return McpRankedResult(
        sample_id=f'fsld:{sound_id}',
        audio_path=membership['audio_path'],
        resolved_audio_path=str(wav_path.resolve()),
        rank=rank,
        dense_score=0.25,
        bm25_score=1.0,
        fused_score=fused_score,
        effective_bpm=bpm,
        effective_bpm_source='annotated' if bpm is not None else None,
        labels=membership,
        descriptors=None,
        observations=[
            Observation(field='role', status='passed', value=role, source='catalog'),
        ],
    )


def _make_response(role: str, hits: list[McpRankedResult]) -> McpRetrieveResponse:
    return McpRetrieveResponse(
        catalog='proxy',
        query=Query(role=role, text=f'{role} loop', bpm=Tempo(target=120.0, tolerance=0.05)),
        artifact_references=['audio.manifest.json'],
        configuration_reference='musa:strict-hybrid-v1',
        ranking_score='fused_score',
        candidate_count=10,
        results=hits,
        diagnostics=[
            AggregateDiagnostic(field='role', passed=len(hits), failed=10 - len(hits), missing=0),
            AggregateDiagnostic(field='bpm', passed=len(hits), failed=10 - len(hits), missing=0),
        ],
    )


def test_probe_wav_duration_and_effective_playrate(tmp_path: Path):
    pcm_wav = _write_wav(tmp_path / 'pcm.wav', 2.0, pcm16=True)
    flt_wav = _write_wav(tmp_path / 'flt.wav', 4.0, pcm16=False)
    assert math.isclose(probe_wav_duration_sec(pcm_wav), 2.0, abs_tol=1e-4)
    assert math.isclose(probe_wav_duration_sec(flt_wav), 4.0, abs_tol=1e-4)

    # Half / 1x / 2x selection mirrors xDarkzx/Reaper-MCP load_loops.
    assert math.isclose(compute_effective_playrate(125.0, 120.0), 0.96, rel_tol=1e-6)
    assert math.isclose(compute_effective_playrate(120.0, 120.0), 1.0, rel_tol=1e-6)
    assert math.isclose(compute_effective_playrate(60.0, 120.0), 1.0, rel_tol=1e-6)
    assert math.isclose(compute_effective_playrate(240.0, 120.0), 1.0, rel_tol=1e-6)
    assert math.isclose(compute_effective_playrate(None, 120.0), 1.0, rel_tol=1e-6)
    assert math.isclose(compute_effective_playrate(125.0, 120.0, match_tempo=False), 1.0, rel_tol=1e-6)


def test_playrate_aware_vs_top1_selection_and_canonical_ties(tmp_path: Path):
    w1 = _write_wav(tmp_path / 'd1.wav', 1.92)
    w2 = _write_wav(tmp_path / 'd2.wav', 2.0)
    w3 = _write_wav(tmp_path / 'd3.wav', 2.0)

    # Rank 1 needs heavy stretching (145 -> 120, rate ~0.8276), rank 2 is exact 120 BPM.
    h1 = _make_hit(w1, 100, 'drums', rank=1, bpm=145.0)
    h2 = _make_hit(w2, 200, 'drums', rank=2, bpm=120.0)

    chosen_top1, rate_top1 = select_candidate([h1, h2], 120.0, selection_mode='top1')
    assert chosen_top1.sample_id == 'fsld:100'
    assert math.isclose(rate_top1, 120.0 / 145.0, rel_tol=1e-6)

    chosen_pr, rate_pr = select_candidate([h1, h2], 120.0, selection_mode='playrate_aware')
    assert chosen_pr.sample_id == 'fsld:200'
    assert math.isclose(rate_pr, 1.0, rel_tol=1e-6)

    # When both are exact 120 BPM, rank 1 wins cleanly.
    h1_exact = _make_hit(w1, 100, 'drums', rank=1, bpm=120.0)
    h3_exact = _make_hit(w3, 50, 'drums', rank=2, bpm=120.0)
    chosen_tie, _ = select_candidate([h1_exact, h3_exact], 120.0, selection_mode='playrate_aware')
    assert chosen_tie.sample_id == 'fsld:100'


def test_compose_timeline_bar_grid_tiling_trimming_mix_and_load_loops_payload(tmp_path: Path):
    # At 120 BPM (4/4), 1 bar = 2.0 s, 4-bar section = 8.0 s.
    # drums: 125 BPM, 1.92 s raw -> stretched = 1.92 / 0.96 = 2.0 s -> 4 copies -> duplicate_count = 3
    # bass: 120 BPM, 8.0 s raw -> exact 4-bar fit -> duplicate_count = 0, trim_length_sec = None
    # keys: 120 BPM, 12.0 s raw -> exceeds 8.0 s section -> duplicate_count = 0, trim_length_sec = 8.0
    w_drums = _write_wav(tmp_path / 'drums.wav', 1.92)
    w_bass = _write_wav(tmp_path / 'bass.wav', 8.0)
    w_keys = _write_wav(tmp_path / 'keys.wav', 12.0)

    plan = ArrangementPlan.model_validate(
        {
            'user_prompt': '8-bar groove',
            'project_bpm': 120.0,
            'beats_per_bar': 4,
            'key': 'C',
            'total_bars': 8,
            'sections': [
                {'name': 'intro', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['drums', 'keys']},
                {'name': 'groove', 'start_bar': 4, 'end_bar': 8, 'active_roles': ['drums', 'bass', 'keys']},
            ],
            'tracks': [
                {'role': 'drums', 'query': {'role': 'drums', 'text': 'drums'}},
                {'role': 'bass', 'query': {'role': 'bass', 'text': 'bass'}, 'volume_db': -4.5},
                {'role': 'keys', 'query': {'role': 'keys', 'text': 'keys'}},
            ],
        }
    )

    responses = {
        'drums': _make_response('drums', [_make_hit(w_drums, 1, 'drums', rank=1, bpm=125.0)]),
        'bass': _make_response('bass', [_make_hit(w_bass, 2, 'bass', rank=1, bpm=120.0)]),
        'keys': _make_response('keys', [_make_hit(w_keys, 3, 'keys', rank=1, bpm=120.0)]),
    }

    timeline = compose_timeline(plan, responses, selection_mode='playrate_aware')
    assert timeline.errors == []
    assert len(timeline.placements) == 5

    by_key = {(op.section_name, op.role): op for op in timeline.placements}
    # Intro (bar 0 -> 0.0 s)
    assert by_key[('intro', 'drums')].loop_entry.position_sec == 0.0
    assert by_key[('intro', 'drums')].duplicate_count == 3
    assert by_key[('intro', 'drums')].trim_length_sec is None
    assert math.isclose(by_key[('intro', 'drums')].effective_playrate, 0.96, rel_tol=1e-6)

    assert by_key[('intro', 'keys')].loop_entry.position_sec == 0.0
    assert by_key[('intro', 'keys')].duplicate_count == 0
    assert by_key[('intro', 'keys')].trim_length_sec == 8.0

    # Groove (bar 4 -> 8.0 s)
    assert by_key[('groove', 'bass')].loop_entry.position_sec == 8.0
    assert by_key[('groove', 'bass')].duplicate_count == 0
    assert by_key[('groove', 'bass')].trim_length_sec is None

    # Default role mix + planner override on bass.
    mix_by_role = {m.role: m for m in timeline.mix_ops}
    assert mix_by_role['drums'].volume_db == DEFAULT_ROLE_MIX['drums'][0]
    assert mix_by_role['bass'].volume_db == -4.5
    assert mix_by_role['keys'].volume_db == DEFAULT_ROLE_MIX['keys'][0]
    assert mix_by_role['keys'].pan == DEFAULT_ROLE_MIX['keys'][1]

    # Bridge payload matches ReaperLoopEntry count and fields.
    payload = timeline_to_load_loops_payload(timeline)
    assert len(payload) == 5
    assert payload[0]['track_name'] == 'drums'
    assert payload[0]['source_bpm'] == 125.0


def test_compose_timeline_preserves_strict_failures_without_relaxation(tmp_path: Path):
    w_drums = _write_wav(tmp_path / 'drums.wav', 2.0)
    w_missing = _write_wav(tmp_path / 'missing.wav', 2.0)
    hit_missing = _make_hit(w_missing, 9, 'keys', rank=1, bpm=120.0)
    w_missing.unlink()

    plan = ArrangementPlan.model_validate(
        {
            'user_prompt': 'strict error check',
            'project_bpm': 120.0,
            'total_bars': 4,
            'sections': [
                {'name': 'main', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['drums', 'bass', 'keys', 'lead']},
            ],
            'tracks': [
                {'role': 'drums', 'query': {'role': 'drums'}},
                {'role': 'bass', 'query': {'role': 'bass'}},
                {'role': 'keys', 'query': {'role': 'keys'}},
                {'role': 'lead', 'query': {'role': 'lead'}},
            ],
        }
    )

    responses = {
        'drums': _make_response('drums', [_make_hit(w_drums, 1, 'drums', rank=1, bpm=120.0)]),
        'bass': _make_response('bass', []),  # zero eligible loops
        'keys': _make_response('keys', [hit_missing]),  # missing on disk
        # lead intentionally omitted -> missing_role_response
    }

    timeline = compose_timeline(plan, responses)
    assert [op.role for op in timeline.placements] == ['drums']
    assert [m.role for m in timeline.mix_ops] == ['drums']
    err_codes = {e.role: e.code for e in timeline.errors}
    assert err_codes == {
        'bass': 'no_eligible_loops',
        'keys': 'missing_audio_file',
        'lead': 'missing_role_response',
    }
