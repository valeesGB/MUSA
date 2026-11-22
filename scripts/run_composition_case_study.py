#!/usr/bin/env python3
"""Run a repeatable end-to-end RM-009 composition case study in live macOS REAPER 7.84.

Exercises:
  1. Single natural-language prompt -> QueryPlanner -> multimodal CLAP + BM25 musa_retrieve
     over all 400 FSLD proxy loops -> lightweight CompositionEngine (multi-section 8-bar
     arrangement, playrate_aware vs top1 comparison, tiling/trimming, default role mix)
     -> live REAPER 7.84 timeline + .rpp snapshot.
  2. Natural-language listen-and-revise update freezing drums & keys while swapping bass
     and lowering keys to -4.0 dB -> REAPER readback verification + revised .rpp snapshot.
  3. Negative-control impossible tempo constraint (99999 BPM) verifying zero results,
     explicit CompositionError, and zero REAPER project corruption.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from musa.composition import (
    ArrangementPlan,
    CompositionOrchestrator,
    CompositionTimeline,
    compose_timeline,
)
from musa.composition.executor import clean_reaper_ipc_dir, parse_mcp_tool_json
from musa.planner import MockPlannerBackend, OpenAICompatibleBackend, QueryPlanner

INITIAL_PROMPT = (
    'Create an 8-bar 120 BPM C-major electronic groove: 4-bar intro with punchy '
    'rhythmic drums and mellow electric keyboard chords, followed by a 4-bar main '
    'groove adding a warm deep bassline.'
)

REVISION_PROMPT = (
    'Keep the drums and keys frozen, swap the bassline for an electronic synth jam '
    'groove, and bring the keys down to -4 dB.'
)

IMPOSSIBLE_PROMPT = 'Create a 4-bar 99999 BPM C-major solo bass groove.'


def _mock_plan_v1() -> dict:
    return {
        'user_prompt': INITIAL_PROMPT,
        'project_bpm': 120.0,
        'beats_per_bar': 4,
        'key': 'C',
        'total_bars': 8,
        'sections': [
            {'name': 'intro', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['drums', 'keys']},
            {'name': 'groove', 'start_bar': 4, 'end_bar': 8, 'active_roles': ['drums', 'bass', 'keys']},
        ],
        'tracks': [
            {
                'role': 'drums',
                'query': {
                    'text': 'punchy rhythmic drum beat loop',
                    'role': 'drums',
                    'bpm': {'target': 120.0, 'tolerance': 0.05},
                    'top_k': 5,
                },
            },
            {
                'role': 'bass',
                'query': {
                    'text': 'warm deep bass groove loop',
                    'role': 'bass',
                    'bpm': {'target': 120.0, 'tolerance': 0.04},
                    'key': 'C',
                    'top_k': 5,
                },
            },
            {
                'role': 'keys',
                'query': {
                    'text': 'mellow electric keyboard chords loop',
                    'role': 'keys',
                    'bpm': {'target': 120.0, 'tolerance': 0.04},
                    'key': 'C',
                    'top_k': 5,
                },
            },
        ],
        'rationale': '4-bar drums+keys intro building into 4-bar full groove with C-major bass.',
    }


def _mock_plan_v2() -> dict:
    base = _mock_plan_v1()
    return {
        **base,
        'tracks': [
            {**base['tracks'][0], 'frozen': True},
            {
                'role': 'bass',
                'query': {
                    'text': 'electronic synth jam groove 120bpm',
                    'role': 'bass',
                    'bpm': {'target': 120.0, 'tolerance': 0.04},
                    'key': 'C',
                    'top_k': 5,
                },
                'frozen': False,
            },
            {**base['tracks'][2], 'volume_db': -4.0, 'frozen': True},
        ],
        'rationale': 'Froze drums and keys, swapped bass query to electronic synth jam groove, trimmed keys to -4 dB.',
    }


def _mock_plan_impossible() -> dict:
    return {
        'user_prompt': IMPOSSIBLE_PROMPT,
        'project_bpm': 120.0,
        'beats_per_bar': 4,
        'key': 'C',
        'total_bars': 4,
        'sections': [
            {'name': 'main', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['bass']},
        ],
        'tracks': [
            {
                'role': 'bass',
                'query': {
                    'text': 'warm deep bass groove loop',
                    'role': 'bass',
                    'bpm': {'target': 99999.0, 'tolerance': 0.0},
                    'top_k': 5,
                },
            },
        ],
        'rationale': 'Negative-control query exercising strict impossible BPM diagnostics.',
    }


def _sanitize_text(text: str, replacements: list[tuple[str, str]]) -> str:
    out = text
    for old, new in replacements:
        if old:
            out = out.replace(old, new)
    return out


async def run_case_study(args: argparse.Namespace) -> dict:
    repo_root = Path(__file__).resolve().parents[1]
    profile_path = (repo_root / 'configs/reaper_mcp/musa-reaper-profile.json').resolve()
    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    rpp_tmp = Path(args.sandbox_dir).resolve() / 'rpp_out'
    rpp_tmp.mkdir(parents=True, exist_ok=True)

    if args.planner_backend == 'mock':
        backend = MockPlannerBackend(
            [_mock_plan_v1(), _mock_plan_v2(), _mock_plan_impossible()],
            model_name='mock-planner-v1-case-study',
        )
    else:
        backend = OpenAICompatibleBackend(model=args.llm_model, base_url=args.llm_base_url)

    planner = QueryPlanner(backend, max_retries=2)
    orchestrator = CompositionOrchestrator(
        planner,
        selection_mode=args.selection_mode,
        use_bm25=True,
        default_top_k=5,
    )

    musa_args = [
        '-m', 'musa.mcp.server',
        '--bundle', str(args.bundle.resolve()),
        '--audio-root', str(args.audio_root.resolve()),
        '--catalog', args.catalog,
    ]
    if args.checkpoint is not None:
        musa_args.extend(['--checkpoint', str(args.checkpoint.resolve()), '--device', args.device])

    musa_params = StdioServerParameters(
        command=str(args.musa_python),
        args=musa_args,
        env={**os.environ, 'PYTHONPATH': str(repo_root / 'src')},
    )
    reaper_params = StdioServerParameters(
        command=str(args.reaper_python),
        args=['-m', 'reaper_mcp.main'],
        env={
            **os.environ,
            'REAPER_MCP_PROFILE_FILE': str(profile_path),
            'REAPER_MCP_NO_SUPERSEDE': '1',
        },
    )

    reaper_proc = None
    if args.launch_reaper_sandbox:
        sandbox = Path(args.sandbox_dir).resolve()
        sandbox.mkdir(parents=True, exist_ok=True)
        cfg = sandbox / 'reaper.ini'
        cfg.write_text('[REAPER]\nlastproject=\n', encoding='utf-8')
        clean_reaper_ipc_dir()
        reaper_proc = subprocess.Popen(
            [
                str(args.reaper_bin),
                '-new', '-nosplash', '-ignoreerrors', '-newinst',
                '-cfgfile', str(cfg),
                str(args.lua_bridge.resolve()),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=os.environ.copy(),
        )

    replacements = [
        (str(args.audio_root.resolve()), '<MUSA_ROOT>'),
        (str(args.bundle.resolve()), '<MUSA_BUNDLE>'),
        (str(rpp_tmp.resolve()), '<SESSION_DIR>'),
        (str(Path.home().resolve()), '<HOME>'),
    ]
    if args.checkpoint is not None:
        replacements.append((str(args.checkpoint.resolve()), '<CLAP_CHECKPOINT>'))

    try:
        async with stdio_client(musa_params) as (m_read, m_write):
            async with ClientSession(m_read, m_write) as musa_session:
                await musa_session.initialize()
                musa_tools = sorted(t.name for t in (await musa_session.list_tools()).tools)
                assert musa_tools == ['musa_catalog_status', 'musa_compose_plan', 'musa_retrieve']

                async with stdio_client(reaper_params) as (r_read, r_write):
                    async with ClientSession(r_read, r_write) as reaper_session:
                        await reaper_session.initialize()
                        reaper_tools = sorted(t.name for t in (await reaper_session.list_tools()).tools)
                        assert len(reaper_tools) == 18
                        connect_sec = await orchestrator.wait_for_reaper_bridge(reaper_session)

                        # Stage 1: Single-prompt -> Planner -> CLAP+BM25 -> Composition -> REAPER v1
                        state_v1 = await orchestrator.plan_and_retrieve_mcp(INITIAL_PROMPT, musa_session)
                        if args.checkpoint is not None:
                            assert state_v1.catalog_status.encoder_loaded is True
                            assert state_v1.catalog_status.encoder_verified is True
                        assert state_v1.timeline.errors == [], f'Unexpected v1 errors: {state_v1.timeline.errors}'

                        # Also compute top1 counterfactual + verify musa_compose_plan MCP parity.
                        timeline_v1_top1 = compose_timeline(
                            state_v1.plan, state_v1.retrieval_responses, selection_mode='top1'
                        )
                        mcp_comp_res = await musa_session.call_tool(
                            'musa_compose_plan',
                            {
                                'plan_json': state_v1.plan.model_dump_json(),
                                'role_responses_json': json.dumps(
                                    {r: resp.model_dump(mode='json') for r, resp in state_v1.retrieval_responses.items()}
                                ),
                                'selection_mode': args.selection_mode,
                            },
                        )
                        assert not mcp_comp_res.isError
                        mcp_comp_timeline = CompositionTimeline.model_validate_json(mcp_comp_res.content[0].text)
                        assert mcp_comp_timeline == state_v1.timeline

                        v1_rpp = rpp_tmp / 'session_v1_initial.rpp'
                        reaper_v1 = await orchestrator.apply_timeline_to_reaper(
                            reaper_session, state_v1.timeline, save_rpp=v1_rpp
                        )

                        # Stage 2: Listen-and-revise natural-language swap preserving frozen tracks
                        state_v2 = await orchestrator.revise_and_retrieve_mcp(
                            state_v1,
                            REVISION_PROMPT,
                            musa_session,
                            session_readback={'tracks': reaper_v1['tracks'], 'items': reaper_v1['items']},
                        )
                        assert state_v2.timeline.errors == []
                        assert state_v2.plan.track_by_role('drums').frozen is True
                        assert state_v2.plan.track_by_role('keys').frozen is True
                        assert state_v2.plan.track_by_role('bass').frozen is False

                        v2_rpp = rpp_tmp / 'session_v2_revised.rpp'
                        reaper_v2 = await orchestrator.apply_revision_to_reaper(
                            reaper_session, state_v1.plan, state_v2, save_rpp=v2_rpp
                        )

                        # Assert drums & keys items stayed untouched while keys mix updated to -4.0 dB
                        v1_tracks_by_idx = {t['index']: t for t in reaper_v1['tracks']['tracks']}
                        v2_tracks_by_idx = {t['index']: t for t in reaper_v2['tracks']['tracks']}
                        v1_frozen_items = sorted(
                            (v1_tracks_by_idx[i['track_index']]['name'], i['source_filename'], round(i['position'], 3), round(i['length'], 3), round(i['playrate'], 4))
                            for i in reaper_v1['items']['items']
                            if v1_tracks_by_idx[i['track_index']]['name'] in ('drums', 'keys')
                        )
                        v2_frozen_items = sorted(
                            (v2_tracks_by_idx[i['track_index']]['name'], i['source_filename'], round(i['position'], 3), round(i['length'], 3), round(i['playrate'], 4))
                            for i in reaper_v2['items']['items']
                            if v2_tracks_by_idx[i['track_index']]['name'] in ('drums', 'keys')
                        )
                        assert v1_frozen_items == v2_frozen_items, (
                            f'Frozen tracks mutated:\nv1={v1_frozen_items}\nv2={v2_frozen_items}'
                        )
                        v2_keys_track = next(t for t in reaper_v2['tracks']['tracks'] if t['name'] == 'keys')
                        assert math.isclose(float(v2_keys_track['volume_db']), -4.0, abs_tol=0.05)

                        # Stage 3: Negative control (impossible BPM) -> strict zero results & untouched REAPER
                        reaper_before_neg = await orchestrator.read_reaper_session(reaper_session)
                        state_neg = await orchestrator.plan_and_retrieve_mcp(IMPOSSIBLE_PROMPT, musa_session)
                        assert state_neg.retrieval_responses['bass'].results == []
                        assert state_neg.timeline.placements == []
                        assert len(state_neg.timeline.errors) == 1
                        assert state_neg.timeline.errors[0].code == 'no_eligible_loops'
                        reaper_after_neg = await orchestrator.read_reaper_session(reaper_session)
                        assert reaper_after_neg['project']['track_count'] == reaper_before_neg['project']['track_count']
                        assert len(reaper_after_neg['items']['items']) == len(reaper_before_neg['items']['items'])

                        # Save sanitized JSON and .rpp artifacts
                        def _write_json(filename: str, obj: dict) -> None:
                            raw = json.dumps(obj, indent=2, allow_nan=False)
                            (out_dir / filename).write_text(
                                _sanitize_text(raw, replacements) + '\n', encoding='utf-8'
                            )

                        _write_json('arrangement_plan_v1.json', state_v1.plan.model_dump(mode='json'))
                        _write_json('arrangement_plan_v2.json', state_v2.plan.model_dump(mode='json'))
                        _write_json('composition_timeline_v1.json', state_v1.timeline.model_dump(mode='json'))
                        _write_json('composition_timeline_v1_top1.json', timeline_v1_top1.model_dump(mode='json'))
                        _write_json('composition_timeline_v2.json', state_v2.timeline.model_dump(mode='json'))
                        _write_json(
                            'retrieval_responses_v1.json',
                            {
                                'catalog_status': state_v1.catalog_status.model_dump(mode='json'),
                                'responses': {
                                    r: resp.model_dump(mode='json')
                                    for r, resp in state_v1.retrieval_responses.items()
                                },
                            },
                        )
                        _write_json(
                            'retrieval_responses_v2.json',
                            {
                                'responses': {
                                    r: resp.model_dump(mode='json')
                                    for r, resp in state_v2.retrieval_responses.items()
                                },
                            },
                        )
                        _write_json('session_v1_readback.json', reaper_v1)
                        _write_json('session_v2_readback.json', reaper_v2)
                        _write_json(
                            'negative_control_impossible.json',
                            {
                                'prompt': IMPOSSIBLE_PROMPT,
                                'plan': state_neg.plan.model_dump(mode='json'),
                                'retrieval_response': state_neg.retrieval_responses['bass'].model_dump(mode='json'),
                                'timeline': state_neg.timeline.model_dump(mode='json'),
                                'reaper_tracks_before': reaper_before_neg['project']['track_count'],
                                'reaper_tracks_after': reaper_after_neg['project']['track_count'],
                                'reaper_items_before': len(reaper_before_neg['items']['items']),
                                'reaper_items_after': len(reaper_after_neg['items']['items']),
                            },
                        )

                        for src_rpp, dest_name in (
                            (v1_rpp, 'session_v1_initial.rpp'),
                            (v2_rpp, 'session_v2_revised.rpp'),
                        ):
                            (out_dir / dest_name).write_text(
                                _sanitize_text(src_rpp.read_text(encoding='utf-8', errors='replace'), replacements),
                                encoding='utf-8',
                            )

                        return {
                            'planner_backend': backend.backend_name,
                            'planner_model': backend.model_name,
                            'bridge_connect_sec': connect_sec,
                            'musa_tools': musa_tools,
                            'reaper_tool_count': len(reaper_tools),
                            'v1_selected_playrate_aware': {
                                op.role: {
                                    'sample_id': op.sample_id,
                                    'rank': op.retrieval_rank,
                                    'playrate': round(op.effective_playrate, 4),
                                    'duplicate_count': op.duplicate_count,
                                    'trim_length_sec': op.trim_length_sec,
                                }
                                for op in state_v1.timeline.placements
                            },
                            'v1_selected_top1': {
                                op.role: {
                                    'sample_id': op.sample_id,
                                    'rank': op.retrieval_rank,
                                    'playrate': round(op.effective_playrate, 4),
                                }
                                for op in timeline_v1_top1.placements
                            },
                            'v1_reaper_items_count': len(reaper_v1['items']['items']),
                            'v2_reaper_items_count': len(reaper_v2['items']['items']),
                            'v2_bass_selected': next(
                                (op.sample_id for op in state_v2.timeline.placements if op.role == 'bass'), None
                            ),
                            'v2_keys_volume_db': v2_keys_track['volume_db'],
                            'frozen_tracks_preserved': True,
                            'negative_control_error_code': state_neg.timeline.errors[0].code,
                            'artifacts_written': sorted(p.name for p in out_dir.iterdir()),
                        }
    finally:
        if reaper_proc is not None:
            reaper_proc.terminate()
            try:
                reaper_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                reaper_proc.kill()
                reaper_proc.wait(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--audio-root', type=Path, required=True)
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    parser.add_argument('--planner-backend', choices=['mock', 'openai'], default='mock')
    parser.add_argument('--llm-base-url', default=None)
    parser.add_argument('--llm-model', default=None)
    parser.add_argument('--selection-mode', choices=['playrate_aware', 'top1'], default='playrate_aware')
    parser.add_argument('--musa-python', type=Path, default=Path(sys.executable))
    parser.add_argument('--reaper-python', type=Path, required=True)
    parser.add_argument('--launch-reaper-sandbox', action='store_true')
    parser.add_argument('--reaper-bin', type=Path, default=Path('/Applications/REAPER.app/Contents/MacOS/REAPER'))
    parser.add_argument('--lua-bridge', type=Path)
    parser.add_argument('--sandbox-dir', type=Path, default=Path('/tmp/musa-task068-reaper-sandbox'))
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    if args.launch_reaper_sandbox and args.lua_bridge is None:
        parser.error('--lua-bridge is required when --launch-reaper-sandbox is set')

    summary = asyncio.run(run_case_study(args))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
