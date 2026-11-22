#!/usr/bin/env python3
"""Run a repeatable qualitative MUSA + REAPER MCP case study with a revision step."""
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
        _clean_ipc_dir()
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
                status_raw = _parse_tool_json(await musa_session.call_tool('musa_catalog_status', {}))
                if args.checkpoint is not None:
                    assert status_raw.get('encoder_loaded') is True, f'Expected CLAP encoder loaded: {status_raw}'
                    assert status_raw.get('encoder_verified') is True, f'Expected CLAP encoder verified: {status_raw}'

                queries = {
                    'drums': {'role': 'drums', 'bpm_target': 125.0, 'bpm_tolerance': 0.02, 'top_k': 3},
                    'bass': {'role': 'bass', 'bpm_target': 120.0, 'bpm_tolerance': 0.04, 'key': 'C', 'top_k': 3},
                    'keys': {'role': 'keys', 'bpm_target': 120.0, 'bpm_tolerance': 0.04, 'key': 'C', 'top_k': 3},
                }
                if args.checkpoint is not None:
                    queries['drums']['text'] = 'punchy rhythmic drum beat loop'
                    queries['bass']['text'] = 'warm deep bass groove loop'
                    queries['keys']['text'] = 'mellow electric keyboard chords loop'
                role_responses: dict[str, McpRetrieveResponse] = {}
                raw_responses: dict[str, dict] = {}
                for role, qargs in queries.items():
                    r = await musa_session.call_tool('musa_retrieve', qargs)
                    assert not r.isError, f'musa_retrieve failed for {role}: {r}'
                    parsed_dict = _parse_tool_json(r)
                    raw_responses[role] = parsed_dict
                    role_responses[role] = McpRetrieveResponse.model_validate(parsed_dict)

                assert len(role_responses['bass'].results) >= 2, 'Need >=2 bass candidates for revision swap'

                async with stdio_client(reaper_params) as (r_read, r_write):
                    async with ClientSession(r_read, r_write) as reaper_session:
                        await reaper_session.initialize()
                        reaper_tools = sorted(t.name for t in (await reaper_session.list_tools()).tools)
                        assert len(reaper_tools) == 18

                        # Wait for REAPER Lua bridge
                        t0 = time.time()
                        ready = False
                        for _ in range(90):
                            res = await reaper_session.call_tool('project_get_info', {})
                            if not res.isError and _parse_tool_json(res).get('success', False):
                                ready = True
                                break
                            await asyncio.sleep(0.5)
                        if not ready:
                            raise RuntimeError('REAPER Lua bridge did not respond within 45s')
                        connect_sec = round(time.time() - t0, 2)

                        # Stage 1: Initial 3-track arrangement (rank-1 per role)
                        v1_entries, v1_errs = build_load_loops_plan(
                            role_responses,
                            project_bpm=args.project_bpm,
                            start_bars={'drums': 0.0, 'bass': 0.0, 'keys': 0.0},
                            rank_indices={'drums': 0, 'bass': 0, 'keys': 0},
                        )
                        assert not v1_errs
                        v1_load = _parse_tool_json(
                            await reaper_session.call_tool(
                                'load_loops',
                                {
                                    'loops': json.dumps([e.model_dump(mode='json') for e in v1_entries]),
                                    'project_bpm': args.project_bpm,
                                    'match_tempo': True,
                                },
                            )
                        )
                        assert v1_load['loops_loaded'] == 3 and v1_load['errors'] == []

                        # Extend 1-bar drums loop to 2 bars and trim bass track level to -3 dB
                        dup_res = _parse_tool_json(
                            await reaper_session.call_tool(
                                'item_duplicate', {'item_index': 0, 'count': 1, 'spacing_sec': 0.0}
                            )
                        )
                        vol_res = _parse_tool_json(
                            await reaper_session.call_tool(
                                'track_set_volume', {'track_index': 1, 'volume_db': -3.0}
                            )
                        )

                        v1_rpp = rpp_tmp / 'session_v1_initial.rpp'
                        save_v1 = _parse_tool_json(
                            await reaper_session.call_tool('project_save_as', {'path': str(v1_rpp)})
                        )
                        v1_readback = {
                            'project': _parse_tool_json(await reaper_session.call_tool('project_get_info', {}))['data'],
                            'tracks': _parse_tool_json(await reaper_session.call_tool('track_get_all', {}))['data'],
                            'items': _parse_tool_json(
                                await reaper_session.call_tool('item_get_all', {'track_index': -1})
                            )['data'],
                            'load_loops': v1_load,
                            'item_duplicate': dup_res,
                            'track_set_volume': vol_res,
                            'project_save_as': save_v1,
                        }

                        # Stage 2: Listen-and-revise bass track swap (rank-1 -> rank-2)
                        bass_items = _parse_tool_json(
                            await reaper_session.call_tool('item_get_all', {'track_index': 1})
                        )['data']['items']
                        assert len(bass_items) == 1
                        old_bass_idx = bass_items[0]['index']
                        del_res = _parse_tool_json(
                            await reaper_session.call_tool('item_delete', {'item_index': old_bass_idx})
                        )
                        v2_bass_entries, v2_errs = build_load_loops_plan(
                            {'bass': role_responses['bass']},
                            project_bpm=args.project_bpm,
                            start_bars={'bass': 0.0},
                            rank_indices={'bass': 1},
                        )
                        assert not v2_errs
                        v2_load = _parse_tool_json(
                            await reaper_session.call_tool(
                                'load_loops',
                                {
                                    'loops': json.dumps([e.model_dump(mode='json') for e in v2_bass_entries]),
                                    'project_bpm': args.project_bpm,
                                    'match_tempo': True,
                                },
                            )
                        )
                        assert v2_load['loops_loaded'] == 1 and v2_load['tracks_reused'] == ['bass']

                        v2_rpp = rpp_tmp / 'session_v2_revised.rpp'
                        save_v2 = _parse_tool_json(
                            await reaper_session.call_tool('project_save_as', {'path': str(v2_rpp)})
                        )
                        v2_readback = {
                            'project': _parse_tool_json(await reaper_session.call_tool('project_get_info', {}))['data'],
                            'tracks': _parse_tool_json(await reaper_session.call_tool('track_get_all', {}))['data'],
                            'items': _parse_tool_json(
                                await reaper_session.call_tool('item_get_all', {'track_index': -1})
                            )['data'],
                            'deleted_bass_item_index': old_bass_idx,
                            'item_delete': del_res,
                            'load_loops_revision': v2_load,
                            'project_save_as': save_v2,
                        }

                        # Save sanitized artifacts into output_dir
                        (out_dir / 'retrieval_responses.json').write_text(
                            _sanitize_text(
                                json.dumps(
                                    {'catalog_status': status_raw, 'queries': queries, 'responses': raw_responses},
                                    indent=2,
                                ),
                                replacements,
                            ) + '\n',
                            encoding='utf-8',
                        )
                        (out_dir / 'session_v1_readback.json').write_text(
                            _sanitize_text(json.dumps(v1_readback, indent=2), replacements) + '\n',
                            encoding='utf-8',
                        )
                        (out_dir / 'session_v2_readback.json').write_text(
                            _sanitize_text(json.dumps(v2_readback, indent=2), replacements) + '\n',
                            encoding='utf-8',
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
                            'bridge_connect_sec': connect_sec,
                            'reaper_tool_count': len(reaper_tools),
                            'v1_tracks': [t['name'] for t in v1_readback['tracks']['tracks']],
                            'v1_items': [
                                (i['track_index'], i['source_filename'], i['position'], i['length'], i['playrate'])
                                for i in v1_readback['items']['items']
                            ],
                            'v2_items': [
                                (i['track_index'], i['source_filename'], i['position'], i['length'], i['playrate'])
                                for i in v2_readback['items']['items']
                            ],
                            'v2_bass_volume_db': v2_readback['tracks']['tracks'][1]['volume_db'],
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
    parser.add_argument('--checkpoint', type=Path, help='optional pinned CLAP .pt checkpoint for multimodal text queries')
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    parser.add_argument('--musa-python', type=Path, default=Path(sys.executable))
    parser.add_argument('--reaper-python', type=Path, required=True)
    parser.add_argument('--project-bpm', type=float, default=120.0)
    parser.add_argument('--launch-reaper-sandbox', action='store_true')
    parser.add_argument('--reaper-bin', type=Path, default=Path('/Applications/REAPER.app/Contents/MacOS/REAPER'))
    parser.add_argument('--lua-bridge', type=Path)
    parser.add_argument('--sandbox-dir', type=Path, default=Path('/tmp/musa-task062-reaper-sandbox'))
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    if args.launch_reaper_sandbox and args.lua_bridge is None:
        parser.error('--lua-bridge is required when --launch-reaper-sandbox is set')

    summary = asyncio.run(run_case_study(args))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
