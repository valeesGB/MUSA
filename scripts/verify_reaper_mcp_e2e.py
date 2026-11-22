#!/usr/bin/env python3
"""End-to-end dual-MCP verification against a live macOS REAPER instance."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from musa.mcp import McpRetrieveResponse, build_load_loops_plan


def _clean_ipc_dir() -> None:
    ipc = Path(tempfile.gettempdir()) / 'reaper_mcp'
    if ipc.exists():
        for item in ipc.iterdir():
            if item.is_file():
                try:
                    item.unlink()
                except OSError:
                    pass


def _parse_tool_json(call_result) -> dict:
    text = call_result.content[0].text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {'raw_text': text, 'isError': bool(call_result.isError)}


async def run_verification(args: argparse.Namespace) -> dict:
    repo_root = Path(__file__).resolve().parents[1]
    profile_path = (repo_root / 'configs/reaper_mcp/musa-reaper-profile.json').resolve()

    musa_params = StdioServerParameters(
        command=str(args.musa_python),
        args=[
            '-m',
            'musa.mcp.server',
            '--bundle',
            str(args.bundle.resolve()),
            '--audio-root',
            str(args.audio_root.resolve()),
            '--catalog',
            args.catalog,
        ],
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
    report: dict = {
        'profile_path': str(profile_path),
        'project_bpm': args.project_bpm,
        'checks': {},
    }

    if args.launch_reaper_sandbox:
        sandbox = Path(args.sandbox_dir).resolve()
        sandbox.mkdir(parents=True, exist_ok=True)
        cfg = sandbox / 'reaper.ini'
        cfg.write_text('[REAPER]\nlastproject=\n', encoding='utf-8')
        _clean_ipc_dir()
        reaper_proc = subprocess.Popen(
            [
                str(args.reaper_bin),
                '-new',
                '-nosplash',
                '-ignoreerrors',
                '-newinst',
                '-cfgfile',
                str(cfg),
                str(args.lua_bridge.resolve()),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=os.environ.copy(),
        )

    try:
        async with stdio_client(musa_params) as (m_read, m_write):
            async with ClientSession(m_read, m_write) as musa_session:
                await musa_session.initialize()
                musa_tools = sorted(t.name for t in (await musa_session.list_tools()).tools)
                report['checks']['musa_tools'] = musa_tools
                assert {'musa_catalog_status', 'musa_retrieve'}.issubset(set(musa_tools))

                status_res = await musa_session.call_tool('musa_catalog_status', {})
                assert not status_res.isError
                report['checks']['musa_catalog_status'] = _parse_tool_json(status_res)

                async with stdio_client(reaper_params) as (r_read, r_write):
                    async with ClientSession(r_read, r_write) as reaper_session:
                        await reaper_session.initialize()
                        reaper_tools = sorted(t.name for t in (await reaper_session.list_tools()).tools)
                        report['checks']['reaper_tool_count'] = len(reaper_tools)
                        report['checks']['reaper_tools'] = reaper_tools
                        assert len(reaper_tools) == 18

                        # Wait for REAPER Lua bridge readiness
                        proj_info = None
                        t0 = time.time()
                        for _ in range(30):
                            res = await reaper_session.call_tool('project_get_info', {})
                            if not res.isError:
                                parsed = _parse_tool_json(res)
                                if parsed.get('success', True) and 'data' in parsed:
                                    proj_info = parsed
                                    break
                            await asyncio.sleep(0.5)
                        if proj_info is None:
                            raise RuntimeError('REAPER Lua bridge did not respond within 15s')
                        report['checks']['bridge_connect_sec'] = round(time.time() - t0, 2)
                        report['checks']['initial_project_info'] = proj_info

                        # 1. Failure check: zero eligible loops (strict constraints)
                        zero_res = await musa_session.call_tool(
                            'musa_retrieve',
                            {'role': 'bass', 'bpm_target': 999.0, 'bpm_tolerance': 0.0, 'top_k': 3},
                        )
                        assert not zero_res.isError
                        zero_parsed = McpRetrieveResponse.model_validate_json(zero_res.content[0].text)
                        assert zero_parsed.results == []
                        plan_empty, plan_errs = build_load_loops_plan(
                            {'bass': zero_parsed}, project_bpm=args.project_bpm
                        )
                        assert plan_empty == [] and len(plan_errs) == 1
                        proj_after_zero = _parse_tool_json(await reaper_session.call_tool('project_get_info', {}))
                        assert proj_after_zero['data']['track_count'] == 0
                        report['checks']['failure_zero_results'] = {
                            'results_count': 0,
                            'diagnostics': [d.model_dump(mode='json') for d in zero_parsed.diagnostics],
                            'planner_errors': plan_errs,
                            'reaper_track_count_unchanged': proj_after_zero['data']['track_count'],
                        }

                        # 2. Failure check: missing WAV path rejected cleanly by load_loops
                        missing_payload = json.dumps([
                            {
                                'track_name': 'missing_test',
                                'file_path': '/tmp/musa-nonexistent-loop-999999.wav',
                                'position_sec': 0.0,
                                'source_bpm': 120.0,
                            }
                        ])
                        missing_res = await reaper_session.call_tool(
                            'load_loops',
                            {'loops': missing_payload, 'project_bpm': args.project_bpm, 'match_tempo': True},
                        )
                        missing_parsed = _parse_tool_json(missing_res)
                        proj_after_missing = _parse_tool_json(
                            await reaper_session.call_tool('project_get_info', {})
                        )
                        assert proj_after_missing['data']['track_count'] == 0
                        report['checks']['failure_missing_wav'] = {
                            'load_loops_response': missing_parsed,
                            'reaper_track_count_unchanged': proj_after_missing['data']['track_count'],
                        }

                        # 3. Multi-track retrieval (drums @ ~125 BPM, bass @ 120 BPM C, keys @ 120 BPM C)
                        queries = {
                            'drums': {'role': 'drums', 'bpm_target': 125.0, 'bpm_tolerance': 0.02, 'top_k': 3},
                            'bass': {'role': 'bass', 'bpm_target': 120.0, 'bpm_tolerance': 0.04, 'key': 'C', 'top_k': 3},
                            'keys': {'role': 'keys', 'bpm_target': 120.0, 'bpm_tolerance': 0.04, 'key': 'C', 'top_k': 3},
                        }
                        role_responses: dict[str, McpRetrieveResponse] = {}
                        for role, qargs in queries.items():
                            r = await musa_session.call_tool('musa_retrieve', qargs)
                            assert not r.isError, f'musa_retrieve failed for {role}: {r}'
                            role_responses[role] = McpRetrieveResponse.model_validate_json(r.content[0].text)

                        entries, errs = build_load_loops_plan(
                            role_responses,
                            project_bpm=args.project_bpm,
                            start_bars={'drums': 0.0, 'bass': 0.0, 'keys': 0.0},
                        )
                        assert not errs, f'Unexpected planner errors: {errs}'
                        assert len(entries) == 3

                        load_res = await reaper_session.call_tool(
                            'load_loops',
                            {
                                'loops': json.dumps([e.model_dump(mode='json') for e in entries]),
                                'project_bpm': args.project_bpm,
                                'match_tempo': True,
                            },
                        )
                        assert not load_res.isError
                        load_parsed = _parse_tool_json(load_res)
                        assert load_parsed['loops_loaded'] == 3
                        assert load_parsed['errors'] == []

                        tracks_rb = _parse_tool_json(await reaper_session.call_tool('track_get_all', {}))
                        items_rb = _parse_tool_json(await reaper_session.call_tool('item_get_all', {'track_index': -1}))
                        proj_rb = _parse_tool_json(await reaper_session.call_tool('project_get_info', {}))
                        report['checks']['multitrack_placement'] = {
                            'planned_entries': [e.model_dump(mode='json') for e in entries],
                            'load_loops_response': load_parsed,
                            'project_readback': proj_rb['data'],
                            'tracks_readback': tracks_rb['data'],
                            'items_readback': items_rb['data'],
                        }
                        assert proj_rb['data']['bpm'] == args.project_bpm
                        assert tracks_rb['data']['track_count'] == 3
                        assert items_rb['data']['total_items'] == 3

                        # 4. Duplicate + single-step undo verification
                        dup_res = await reaper_session.call_tool(
                            'item_duplicate', {'item_index': 0, 'count': 1, 'spacing_sec': 0.0}
                        )
                        assert not dup_res.isError
                        items_after_dup = _parse_tool_json(
                            await reaper_session.call_tool('item_get_all', {'track_index': -1})
                        )
                        assert items_after_dup['data']['total_items'] == 4

                        undo_dup = _parse_tool_json(
                            await reaper_session.call_tool('project_undo', {'steps': 1})
                        )
                        items_after_undo_dup = _parse_tool_json(
                            await reaper_session.call_tool('item_get_all', {'track_index': -1})
                        )
                        assert items_after_undo_dup['data']['total_items'] == 3

                        # Multi-step undo reverting the 3-track placement batch (3 items + 3 tracks = 6 steps)
                        undo_batch = _parse_tool_json(
                            await reaper_session.call_tool('project_undo', {'steps': 6})
                        )
                        tracks_after_batch_undo = _parse_tool_json(
                            await reaper_session.call_tool('track_get_all', {})
                        )
                        items_after_batch_undo = _parse_tool_json(
                            await reaper_session.call_tool('item_get_all', {'track_index': -1})
                        )
                        report['checks']['undo_verification'] = {
                            'items_after_duplicate': items_after_dup['data']['total_items'],
                            'undo_duplicate_response': undo_dup,
                            'items_after_undo_duplicate': items_after_undo_dup['data']['total_items'],
                            'undo_batch_6_steps_response': undo_batch,
                            'tracks_after_batch_undo': tracks_after_batch_undo['data']['track_count'],
                            'items_after_batch_undo': items_after_batch_undo['data']['total_items'],
                        }

                        # 5. Disconnected REAPER Lua bridge check
                        if reaper_proc is not None:
                            reaper_proc.terminate()
                            try:
                                reaper_proc.wait(timeout=5)
                            except subprocess.TimeoutExpired:
                                reaper_proc.kill()
                                reaper_proc.wait(timeout=5)
                            reaper_proc = None
                            _clean_ipc_dir()
                            disconn_res = await reaper_session.call_tool('project_get_info', {})
                            report['checks']['failure_disconnected_bridge'] = {
                                'isError': bool(disconn_res.isError),
                                'response': _parse_tool_json(disconn_res),
                            }
                            assert disconn_res.isError or not _parse_tool_json(disconn_res).get('success', True)
    finally:
        if reaper_proc is not None:
            reaper_proc.terminate()
            try:
                reaper_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                reaper_proc.kill()
                reaper_proc.wait(timeout=5)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--audio-root', type=Path, required=True)
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--musa-python', type=Path, default=Path(sys.executable))
    parser.add_argument('--reaper-python', type=Path, required=True)
    parser.add_argument('--project-bpm', type=float, default=120.0)
    parser.add_argument('--launch-reaper-sandbox', action='store_true')
    parser.add_argument('--reaper-bin', type=Path, default=Path('/Applications/REAPER.app/Contents/MacOS/REAPER'))
    parser.add_argument('--lua-bridge', type=Path)
    parser.add_argument('--sandbox-dir', type=Path, default=Path('/tmp/musa-task061-reaper-sandbox'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.launch_reaper_sandbox and args.lua_bridge is None:
        parser.error('--lua-bridge is required when --launch-reaper-sandbox is set')

    report = asyncio.run(run_verification(args))
    payload = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + '\n', encoding='utf-8')
    print(payload)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
