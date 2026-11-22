"""Offline tests for REAPER MCP profile, portable client template, and arrangement planner."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
from test_clap import FakeEncoder, sample

from musa.mcp import (
    MusaRetrievalService,
    bars_to_seconds,
    build_load_loops_plan,
    build_query,
    render_client_config,
)
from musa.retrieval.contracts import Sample
from musa.retrieval.dense import extract_embeddings
from musa.retrieval.engine import RetrievalEngine

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = REPO_ROOT / 'configs' / 'reaper_mcp'


def test_reaper_profile_and_client_template_are_portable():
    profile = json.loads((CONFIG_DIR / 'musa-reaper-profile.json').read_text(encoding='utf-8'))
    assert profile['name'] == 'musa-v1'
    assert len(profile['include_tools']) == 18
    assert len(set(profile['include_tools'])) == 18
    assert 'load_loops' in profile['include_tools']
    assert 'project_undo' in profile['include_tools']
    for excluded in ('project_new', 'project_undo_group', 'item_insert_media', 'track_create', 'scan_audio_folder'):
        assert excluded not in profile['include_tools']

    template_text = (CONFIG_DIR / 'mcp-client-config.template.json').read_text(encoding='utf-8')
    assert '/Users/' not in template_text
    assert 'C:\\' not in template_text
    assert 'API_KEY' not in template_text

    with pytest.raises(ValueError, match='missing template variables'):
        render_client_config(CONFIG_DIR / 'mcp-client-config.template.json', {'MUSA_ROOT': '/repo'})

    rendered = render_client_config(
        CONFIG_DIR / 'mcp-client-config.template.json',
        {
            'MUSA_MCP_PYTHON': '/opt/musa/.venv/bin/python',
            'MUSA_BUNDLE': '/opt/musa/bundle',
            'MUSA_AUDIO_ROOT': '/opt/musa',
            'MUSA_CATALOG': 'proxy',
            'MUSA_ROOT': '/opt/musa',
            'REAPER_MCP_PYTHON': '/opt/reaper-mcp/.venv/bin/python',
        },
    )
    assert set(rendered['mcpServers']) == {'musa-retrieval', 'reaper'}
    assert rendered['mcpServers']['reaper']['env']['REAPER_MCP_NO_SUPERSEDE'] == '1'
    assert rendered['mcpServers']['reaper']['env']['REAPER_MCP_PROFILE_FILE'].endswith(
        'configs/reaper_mcp/musa-reaper-profile.json'
    )


def test_bars_to_seconds_and_arrangement_plan(tmp_path: Path):
    assert bars_to_seconds(0, 120.0) == 0.0
    assert bars_to_seconds(1, 120.0) == 2.0
    assert bars_to_seconds(2, 120.0, beats_per_bar=3) == 3.0
    with pytest.raises(ValueError):
        bars_to_seconds(-1, 120.0)
    with pytest.raises(ValueError):
        bars_to_seconds(0, 0.0)

    wav_d = tmp_path / 'drums.wav'
    wav_b = tmp_path / 'bass.wav'
    sf.write(wav_d, np.ones(4800, dtype=np.float32) * 0.1, 48000)
    sf.write(wav_b, np.ones(4800, dtype=np.float32) * 0.2, 48000)

    sd = sample(wav_d, 10, 'drums').model_dump()
    sd['memberships'][0]['bpm'] = 125.0
    sb = sample(wav_b, 20, 'bass').model_dump()
    sb['memberships'][0]['bpm'] = 120.0
    samples = [Sample.model_validate(sd), Sample.model_validate(sb)]

    bundle = tmp_path / 'bundle'
    extract_embeddings(samples, bundle, tmp_path, FakeEncoder())
    service = MusaRetrievalService(RetrievalEngine(bundle, tmp_path))

    res_drums = service.retrieve(build_query(role='drums'))
    res_bass = service.retrieve(build_query(role='bass'))
    res_empty = service.retrieve(build_query(role='keys'))

    entries, errs = build_load_loops_plan(
        {'drums': res_drums, 'bass': res_bass},
        project_bpm=120.0,
        start_bars={'drums': 0.0, 'bass': 1.0},
    )
    assert errs == []
    assert len(entries) == 2
    assert entries[0].track_name == 'drums' and entries[0].source_bpm == 125.0 and entries[0].position_sec == 0.0
    assert entries[1].track_name == 'bass' and entries[1].source_bpm == 120.0 and entries[1].position_sec == 2.0

    # Strict empty role produces an explicit error rather than a silent skip.
    entries_with_empty, errs_empty = build_load_loops_plan(
        {'drums': res_drums, 'keys': res_empty},
        project_bpm=120.0,
    )
    assert len(entries_with_empty) == 1
    assert len(errs_empty) == 1 and errs_empty[0]['role'] == 'keys'

    # Missing file on disk fails explicitly.
    wav_b.unlink()
    _, errs_missing = build_load_loops_plan({'bass': res_bass}, project_bpm=120.0)
    assert len(errs_missing) == 1 and 'missing' in errs_missing[0]['error']
