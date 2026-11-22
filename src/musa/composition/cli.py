"""CLI orchestrator (`musa-compose`) for LLM Query Planner + Composition Engine + REAPER MCP."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import TextIO

from musa.mcp.service import MusaRetrievalService
from musa.planner import MockPlannerBackend, OpenAICompatibleBackend, QueryPlanner
from musa.retrieval.engine import RetrievalEngine

from .executor import (
    CompositionOrchestrator,
    CompositionSessionState,
    clean_reaper_ipc_dir,
    parse_mcp_tool_json,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='musa-compose',
        description='Decompose a natural-language prompt into strict MUSA queries, schedule loops, and optionally drive REAPER via MCP.',
    )
    parser.add_argument('--prompt', required=True, help='natural-language music arrangement prompt')
    parser.add_argument('--bundle', type=Path, required=True, help='portable dense bundle directory')
    parser.add_argument('--audio-root', type=Path, required=True, help='root directory resolving relative audio paths')
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--descriptor-manifest', type=Path, help='optional acoustic descriptor manifest JSON')
    parser.add_argument('--descriptor-root', type=Path, help='optional descriptor output root directory')
    parser.add_argument('--descriptor-input-root', type=Path, help='optional descriptor samples root directory')
    parser.add_argument('--checkpoint', type=Path, help='optional pinned CLAP checkpoint for text queries')
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    parser.add_argument('--dense-only', action='store_true', help='disable BM25 lexical fusion')

    # Planner options
    parser.add_argument('--planner-backend', choices=['openai', 'mock'], default='openai')
    parser.add_argument('--llm-base-url', default=None, help='OpenAI-compatible base URL (or MUSA_LLM_BASE_URL)')
    parser.add_argument('--llm-model', default=None, help='LLM model identifier (or MUSA_LLM_MODEL)')
    parser.add_argument('--max-retries', type=int, default=2, help='bounded schema-repair retries')
    parser.add_argument('--mock-plan-json', type=Path, help='initial ArrangementPlan JSON file for --planner-backend mock')
    parser.add_argument(
        '--mock-revision-json',
        type=Path,
        action='append',
        default=[],
        help='optional sequential revised ArrangementPlan JSON file(s) for --planner-backend mock --interactive',
    )

    # Composition options
    parser.add_argument('--selection-mode', choices=['playrate_aware', 'top1'], default='playrate_aware')
    parser.add_argument('--top-k', type=int, default=5, help='default per-role top_k guidance for planner')

    # Execution / REAPER options
    parser.add_argument('--dry-run', action='store_true', help='run offline without connecting to REAPER MCP')
    parser.add_argument('--interactive', action='store_true', help='enter interactive listen-and-revise prompt loop')
    parser.add_argument('--musa-python', type=Path, default=Path(sys.executable), help='Python interpreter for musa-mcp subprocess')
    parser.add_argument('--reaper-python', type=Path, default=None, help='Python interpreter for xDarkzx/Reaper-MCP')
    parser.add_argument('--launch-reaper-sandbox', action='store_true', help='launch isolated macOS REAPER sandbox')
    parser.add_argument('--reaper-bin', type=Path, default=Path('/Applications/REAPER.app/Contents/MacOS/REAPER'))
    parser.add_argument('--lua-bridge', type=Path, default=None, help='path to reaper_mcp_server.lua')
    parser.add_argument('--sandbox-dir', type=Path, default=Path('/tmp/musa-compose-reaper-sandbox'))
    parser.add_argument('--save-rpp', type=Path, default=None, help='optional path to save REAPER .rpp snapshot')
    parser.add_argument('--output-json', type=Path, default=None, help='optional path to write JSON receipt')
    return parser


def _build_planner(args: argparse.Namespace) -> QueryPlanner:
    if args.planner_backend == 'mock':
        if args.mock_plan_json is None:
            raise ValueError('--mock-plan-json is required when --planner-backend mock')
        queue = [args.mock_plan_json.read_text(encoding='utf-8')]
        for rev_path in args.mock_revision_json:
            queue.append(rev_path.read_text(encoding='utf-8'))
        backend = MockPlannerBackend(queue)
    else:
        backend = OpenAICompatibleBackend(
            model=args.llm_model,
            base_url=args.llm_base_url,
        )
    return QueryPlanner(backend, max_retries=args.max_retries)


def _build_local_service(args: argparse.Namespace) -> MusaRetrievalService:
    encoder = None
    if args.checkpoint is not None:
        from musa.retrieval.clap import ClapEncoder

        encoder = ClapEncoder(args.checkpoint, device=args.device)
    engine = RetrievalEngine(
        args.bundle,
        args.audio_root,
        catalog=args.catalog,
        descriptor_manifest=args.descriptor_manifest,
        descriptor_root=args.descriptor_root,
        descriptor_input_root=args.descriptor_input_root,
        encoder=encoder,
    )
    if encoder is not None:
        engine.verify_encoder()
    return MusaRetrievalService(engine)


def run_dry_session(
    args: argparse.Namespace,
    *,
    stdin: TextIO = sys.stdin,
    stderr: TextIO = sys.stderr,
) -> dict:
    """Run offline composition (and optional interactive revision loop) without REAPER."""
    planner = _build_planner(args)
    service = _build_local_service(args)
    orchestrator = CompositionOrchestrator(
        planner,
        selection_mode=args.selection_mode,
        use_bm25=not args.dense_only,
        default_top_k=args.top_k,
    )
    state = orchestrator.plan_and_retrieve_local(args.prompt, service)
    history: list[dict] = [{'stage': 'initial', **state.to_receipt()}]

    if args.interactive:
        rev_idx = 0
        while True:
            stderr.write('revise> ')
            stderr.flush()
            line = stdin.readline()
            if not line:
                break
            cmd = line.strip()
            if not cmd:
                continue
            if cmd.lower() in ('quit', 'exit', 'q'):
                break
            if cmd.lower() == 'status':
                stderr.write(json.dumps(state.timeline.model_dump(mode='json'), indent=2) + '\n')
                continue
            if cmd.lower().startswith('undo'):
                stderr.write('Dry-run mode: no live REAPER undo stack.\n')
                continue
            rev_idx += 1
            state = orchestrator.revise_and_retrieve_local(state, cmd, service)
            history.append({'stage': f'revision_{rev_idx}', 'revision_prompt': cmd, **state.to_receipt()})

    return {'mode': 'dry_run', 'stages': history}


async def _run_live_reaper_session(
    args: argparse.Namespace,
    *,
    stdin: TextIO = sys.stdin,
    stderr: TextIO = sys.stderr,
) -> dict:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    if args.reaper_python is None:
        raise ValueError('--reaper-python is required unless --dry-run is set')

    repo_root = Path(__file__).resolve().parents[3]
    profile_path = (repo_root / 'configs/reaper_mcp/musa-reaper-profile.json').resolve()
    planner = _build_planner(args)
    orchestrator = CompositionOrchestrator(
        planner,
        selection_mode=args.selection_mode,
        use_bm25=not args.dense_only,
        default_top_k=args.top_k,
    )

    musa_args = [
        '-m', 'musa.mcp.server',
        '--bundle', str(args.bundle.resolve()),
        '--audio-root', str(args.audio_root.resolve()),
        '--catalog', args.catalog,
    ]
    if args.descriptor_manifest is not None:
        musa_args.extend(['--descriptor-manifest', str(args.descriptor_manifest.resolve())])
    if args.descriptor_root is not None:
        musa_args.extend(['--descriptor-root', str(args.descriptor_root.resolve())])
    if args.descriptor_input_root is not None:
        musa_args.extend(['--descriptor-input-root', str(args.descriptor_input_root.resolve())])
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
        if args.lua_bridge is None:
            raise ValueError('--lua-bridge is required when --launch-reaper-sandbox is set')
        sandbox = args.sandbox_dir.resolve()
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

    try:
        async with stdio_client(musa_params) as (m_read, m_write):
            async with ClientSession(m_read, m_write) as musa_session:
                await musa_session.initialize()
                async with stdio_client(reaper_params) as (r_read, r_write):
                    async with ClientSession(r_read, r_write) as reaper_session:
                        await reaper_session.initialize()
                        connect_sec = await orchestrator.wait_for_reaper_bridge(reaper_session)

                        state: CompositionSessionState = await orchestrator.plan_and_retrieve_mcp(
                            args.prompt, musa_session
                        )
                        reaper_v1 = await orchestrator.apply_timeline_to_reaper(
                            reaper_session,
                            state.timeline,
                            save_rpp=args.save_rpp,
                        )
                        history: list[dict] = [
                            {'stage': 'initial', **state.to_receipt(), 'reaper': reaper_v1}
                        ]

                        if args.interactive:
                            rev_idx = 0
                            while True:
                                stderr.write('revise> ')
                                stderr.flush()
                                line = stdin.readline()
                                if not line:
                                    break
                                cmd = line.strip()
                                if not cmd:
                                    continue
                                if cmd.lower() in ('quit', 'exit', 'q'):
                                    break
                                if cmd.lower() == 'status':
                                    rb = await orchestrator.read_reaper_session(reaper_session)
                                    stderr.write(json.dumps(rb, indent=2) + '\n')
                                    continue
                                if cmd.lower().startswith('undo'):
                                    parts = cmd.split()
                                    steps = int(parts[1]) if len(parts) > 1 else 1
                                    undo_res = parse_mcp_tool_json(
                                        await reaper_session.call_tool('project_undo', {'steps': steps})
                                    )
                                    stderr.write(json.dumps(undo_res, indent=2) + '\n')
                                    continue
                                rev_idx += 1
                                prev_plan = state.plan
                                readback_before = await orchestrator.read_reaper_session(reaper_session)
                                state = await orchestrator.revise_and_retrieve_mcp(
                                    state,
                                    cmd,
                                    musa_session,
                                    session_readback=readback_before,
                                )
                                reaper_rev = await orchestrator.apply_revision_to_reaper(
                                    reaper_session,
                                    prev_plan,
                                    state,
                                    save_rpp=args.save_rpp,
                                )
                                history.append(
                                    {
                                        'stage': f'revision_{rev_idx}',
                                        'revision_prompt': cmd,
                                        **state.to_receipt(),
                                        'reaper': reaper_rev,
                                    }
                                )

                        return {
                            'mode': 'live_reaper',
                            'bridge_connect_sec': connect_sec,
                            'stages': history,
                        }
    finally:
        if reaper_proc is not None:
            reaper_proc.terminate()
            try:
                reaper_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                reaper_proc.kill()


def main(
    argv: list[str] | None = None,
    *,
    stdin: TextIO = sys.stdin,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.dry_run or args.reaper_python is None:
            receipt = run_dry_session(args, stdin=stdin, stderr=stderr)
        else:
            receipt = asyncio.run(_run_live_reaper_session(args, stdin=stdin, stderr=stderr))
        payload = json.dumps(receipt, indent=2, allow_nan=False)
        if args.output_json is not None:
            args.output_json.parent.mkdir(parents=True, exist_ok=True)
            args.output_json.write_text(payload + '\n', encoding='utf-8')
        stdout.write(payload + '\n')
        return 0
    except Exception as exc:
        stderr.write(json.dumps({'error': type(exc).__name__, 'message': str(exc)}, allow_nan=False) + '\n')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
