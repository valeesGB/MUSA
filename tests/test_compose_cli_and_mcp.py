"""Offline tests for musa-compose CLI, interactive revision flow, and musa_compose_plan MCP tool."""
from __future__ import annotations

import asyncio
import io
import json
import os
from pathlib import Path
import sys

import numpy as np
import pytest
import soundfile as sf
from test_clap import FakeEncoder, sample

from musa.composition import ArrangementPlan, CompositionTimeline
from musa.composition.cli import main as compose_main
from musa.mcp import McpRetrieveResponse, MusaRetrievalService, build_query
from musa.mcp.server import build_mcp_server
from musa.retrieval.contracts import Sample
from musa.retrieval.dense import extract_embeddings
from musa.retrieval.engine import RetrievalEngine

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def compose_fixture(tmp_path: Path):
    wav_d = tmp_path / 'drums_125.wav'
    wav_b1 = tmp_path / 'bass_120_a.wav'
    wav_b2 = tmp_path / 'bass_120_b.wav'
    # 1.92 s @ 125 BPM -> 2.0 s @ 120 BPM (1 bar); 4.0 s @ 120 BPM (2 bars)
    sf.write(wav_d, np.ones(int(48000 * 1.92), dtype=np.float32) * 0.1, 48000)
    sf.write(wav_b1, np.ones(int(48000 * 4.0), dtype=np.float32) * 0.2, 48000)
    sf.write(wav_b2, np.ones(int(48000 * 8.0), dtype=np.float32) * 0.15, 48000)

    sd = sample(wav_d, 10, 'drums').model_dump()
    sd['memberships'][0]['bpm'] = 125.0
    sd['memberships'][0]['key'] = None

    sb1 = sample(wav_b1, 20, 'bass').model_dump()
    sb1['memberships'][0]['bpm'] = 120.0
    sb1['memberships'][0]['key'] = 'C'

    sb2 = sample(wav_b2, 30, 'bass').model_dump()
    sb2['memberships'][0]['bpm'] = 120.0
    sb2['memberships'][0]['key'] = 'C'

    samples = [Sample.model_validate(sd), Sample.model_validate(sb1), Sample.model_validate(sb2)]
    bundle = tmp_path / 'bundle'
    extract_embeddings(samples, bundle, tmp_path, FakeEncoder())

    plan_v1 = {
        'user_prompt': '8-bar 120 BPM C groove with drums intro and bass entry',
        'project_bpm': 120.0,
        'beats_per_bar': 4,
        'key': 'C',
        'total_bars': 8,
        'sections': [
            {'name': 'intro', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['drums']},
            {'name': 'groove', 'start_bar': 4, 'end_bar': 8, 'active_roles': ['drums', 'bass']},
        ],
        'tracks': [
            {'role': 'drums', 'query': {'role': 'drums', 'bpm': {'target': 125.0, 'tolerance': 0.04}, 'top_k': 3}},
            {'role': 'bass', 'query': {'role': 'bass', 'bpm': {'target': 120.0, 'tolerance': 0.04}, 'key': 'C', 'top_k': 3}},
        ],
    }
    plan_v2 = {
        **plan_v1,
        'tracks': [
            {**plan_v1['tracks'][0], 'frozen': True},
            {
                'role': 'bass',
                'query': {'role': 'bass', 'bpm': {'target': 120.0, 'tolerance': 0.04}, 'key': 'C', 'top_k': 3},
                'volume_db': -5.0,
                'frozen': False,
            },
        ],
    }

    plan_v1_path = tmp_path / 'plan_v1.json'
    plan_v2_path = tmp_path / 'plan_v2.json'
    plan_v1_path.write_text(json.dumps(plan_v1, indent=2), encoding='utf-8')
    plan_v2_path.write_text(json.dumps(plan_v2, indent=2), encoding='utf-8')

    return {
        'tmp_path': tmp_path,
        'bundle': bundle,
        'plan_v1': plan_v1,
        'plan_v1_path': plan_v1_path,
        'plan_v2_path': plan_v2_path,
    }


def test_musa_compose_cli_dry_run_and_interactive_revision(compose_fixture):
    out_json = compose_fixture['tmp_path'] / 'receipt.json'
    stdout = io.StringIO()
    stderr = io.StringIO()

    # 1. One-shot dry-run
    code = compose_main(
        [
            '--prompt', '8-bar 120 BPM C groove with drums intro and bass entry',
            '--bundle', str(compose_fixture['bundle']),
            '--audio-root', str(compose_fixture['tmp_path']),
            '--planner-backend', 'mock',
            '--mock-plan-json', str(compose_fixture['plan_v1_path']),
            '--dry-run',
            '--output-json', str(out_json),
        ],
        stdout=stdout,
        stderr=stderr,
    )
    assert code == 0, stderr.getvalue()
    receipt = json.loads(stdout.getvalue())
    assert receipt['mode'] == 'dry_run'
    assert len(receipt['stages']) == 1
    timeline = CompositionTimeline.model_validate(receipt['stages'][0]['timeline'])
    assert timeline.errors == []
    assert len(timeline.placements) == 3
    assert out_json.is_file()

    # 2. Interactive listen-and-revise dry-run (frozen drums preserved, bass mix updated)
    stdout_i = io.StringIO()
    stderr_i = io.StringIO()
    stdin_i = io.StringIO('status\nmake bass quieter at -5 dB\nquit\n')
    code_i = compose_main(
        [
            '--prompt', '8-bar 120 BPM C groove with drums intro and bass entry',
            '--bundle', str(compose_fixture['bundle']),
            '--audio-root', str(compose_fixture['tmp_path']),
            '--planner-backend', 'mock',
            '--mock-plan-json', str(compose_fixture['plan_v1_path']),
            '--mock-revision-json', str(compose_fixture['plan_v2_path']),
            '--dry-run',
            '--interactive',
        ],
        stdin=stdin_i,
        stdout=stdout_i,
        stderr=stderr_i,
    )
    assert code_i == 0, stderr_i.getvalue()
    interactive_receipt = json.loads(stdout_i.getvalue())
    assert len(interactive_receipt['stages']) == 2
    rev_stage = interactive_receipt['stages'][1]
    assert rev_stage['stage'] == 'revision_1'
    rev_plan = ArrangementPlan.model_validate(rev_stage['plan'])
    assert rev_plan.track_by_role('drums').frozen is True
    rev_timeline = CompositionTimeline.model_validate(rev_stage['timeline'])
    mix_by_role = {m.role: m for m in rev_timeline.mix_ops}
    assert mix_by_role['bass'].volume_db == -5.0


def test_reaper_profile_remains_18_tools_and_prompt_synced():
    profile = json.loads(
        (REPO_ROOT / 'configs/reaper_mcp/musa-reaper-profile.json').read_text(encoding='utf-8')
    )
    assert len(profile['include_tools']) == 18
    prompt_text = (REPO_ROOT / 'configs/reaper_mcp/arrangement-prompt-v1.md').read_text(encoding='utf-8')
    assert 'ArrangementPlan' in prompt_text
    assert 'musa_compose_plan' in prompt_text
    assert 'item_set_length' in prompt_text


def test_mcp_compose_plan_tool_stdio_roundtrip(compose_fixture):
    pytest.importorskip('mcp')
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    # In-process check
    engine = RetrievalEngine(compose_fixture['bundle'], compose_fixture['tmp_path'])
    mcp_srv = build_mcp_server(MusaRetrievalService(engine))
    tool_names = sorted(t.name for t in mcp_srv._tool_manager.list_tools())
    assert tool_names == ['musa_catalog_status', 'musa_compose_plan', 'musa_retrieve']

    # Real stdio subprocess round-trip: musa_retrieve -> musa_compose_plan
    repo_src = str(REPO_ROOT / 'src')
    params = StdioServerParameters(
        command=sys.executable,
        args=[
            '-m', 'musa.mcp.server',
            '--bundle', str(compose_fixture['bundle']),
            '--audio-root', str(compose_fixture['tmp_path']),
        ],
        env={**os.environ, 'PYTHONPATH': repo_src},
    )

    async def exercise():
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = sorted(t.name for t in (await session.list_tools()).tools)
                assert tools == ['musa_catalog_status', 'musa_compose_plan', 'musa_retrieve']

                drums_res = await session.call_tool(
                    'musa_retrieve', {'role': 'drums', 'bpm_target': 125.0, 'bpm_tolerance': 0.04}
                )
                bass_res = await session.call_tool(
                    'musa_retrieve', {'role': 'bass', 'bpm_target': 120.0, 'key': 'C'}
                )
                assert not drums_res.isError and not bass_res.isError
                role_map = {
                    'drums': json.loads(drums_res.content[0].text),
                    'bass': json.loads(bass_res.content[0].text),
                }

                comp_res = await session.call_tool(
                    'musa_compose_plan',
                    {
                        'plan_json': json.dumps(compose_fixture['plan_v1']),
                        'role_responses_json': json.dumps(role_map),
                        'selection_mode': 'playrate_aware',
                    },
                )
                assert not comp_res.isError, comp_res.content
                timeline = CompositionTimeline.model_validate_json(comp_res.content[0].text)
                assert timeline.errors == []
                assert len(timeline.placements) == 3
                assert timeline.placements[0].duplicate_count == 3

    asyncio.run(exercise())
