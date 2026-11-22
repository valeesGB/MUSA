"""Offline unit and stdio MCP protocol tests for MUSA's retrieval MCP server."""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
import sys

import numpy as np
import pytest
import soundfile as sf
from test_clap import FakeEncoder, sample

from musa.mcp import CatalogStatus, McpRetrieveResponse, MusaRetrievalService, build_query
from musa.mcp.server import build_mcp_server, main as mcp_main
from musa.retrieval.contracts import (
    Descriptors,
    FileReference,
    Manifest,
    Measurement,
    Provenance,
    Sample,
    configuration_hash,
    file_hash,
    write_table,
)
from musa.retrieval.dense import extract_embeddings
from musa.retrieval.engine import RetrievalEngine


def _make_descriptors(sample_obj, estimated_bpm: float | None, lfer: float = 0.6) -> Descriptors:
    prov = Provenance(
        source='librosa-v1',
        reference='test-descriptors',
        row=0,
        transformation='test-fixture',
    )
    bpm_m = (
        Measurement(value=estimated_bpm, provenance=prov)
        if estimated_bpm is not None
        else Measurement(value=None, provenance=prov, failure_reason='no tempo')
    )
    return Descriptors(
        sample_id=sample_obj.sample_id,
        audio_sha256=sample_obj.audio_sha256,
        estimated_bpm=bpm_m,
        lfer=Measurement(value=lfer, provenance=prov),
        spectral_centroid_hz=Measurement(value=900.0, provenance=prov),
        rms_mean=Measurement(value=0.2, provenance=prov),
    )


class CountingEncoder(FakeEncoder):
    def __init__(self):
        super().__init__()
        self.text_calls = 0

    def text(self, prompts):
        self.text_calls += 1
        return super().text(prompts)


@pytest.fixture
def mcp_fixture(tmp_path: Path):
    wav_a = tmp_path / 'bass_loop.wav'
    wav_b = tmp_path / 'drums_loop.wav'
    sf.write(wav_a, np.ones(4800, dtype=np.float32) * 0.2, 48000)
    sf.write(wav_b, np.ones(4800, dtype=np.float32) * 0.1, 48000)

    s1_raw = sample(wav_a, 1, 'bass').model_dump()
    s1_raw['memberships'][0]['bpm'] = 120.0
    s1 = Sample.model_validate(s1_raw)
    # Keep s2 bpm=None so descriptor estimated_bpm fallback is tested too.
    s2_raw = sample(wav_b, 2, 'drums').model_dump()
    s2_raw['memberships'][0]['bpm'] = None
    s2 = Sample.model_validate(s2_raw)

    samples = [s1, s2]
    bundle = tmp_path / 'bundle'
    extract_embeddings(samples, bundle, tmp_path, FakeEncoder())

    desc_dir = tmp_path / 'descriptors'
    desc_dir.mkdir()
    desc_rows = [
        _make_descriptors(s1, estimated_bpm=121.0, lfer=0.72),
        _make_descriptors(s2, estimated_bpm=118.5, lfer=0.30),
    ]
    desc_table = desc_dir / 'descriptors.parquet'
    write_table(desc_rows, desc_table)
    cfg = {'extractor': 'test-librosa-v1'}
    desc_manifest = desc_dir / 'descriptors.manifest.json'
    desc_manifest.write_text(
        Manifest(
            kind='descriptors',
            output=FileReference(path='descriptors.parquet', sha256=file_hash(desc_table)),
            inputs=[FileReference(path='samples.manifest.json', sha256=file_hash(bundle / 'samples.manifest.json'))],
            sample_ids=[r.sample_id for r in desc_rows],
            audio_sha256=[r.audio_sha256 for r in desc_rows],
            extraction_configuration=cfg,
            configuration_sha256=configuration_hash(cfg),
            producer='test',
            code_version='0.1.0',
            preprocessing={'sr': 22050},
            shape=[len(desc_rows)],
        ).model_dump_json(indent=2)
    )
    encoder = CountingEncoder()
    engine = RetrievalEngine(
        bundle,
        tmp_path,
        catalog='proxy',
        descriptor_manifest=desc_manifest,
        descriptor_root=desc_dir,
        descriptor_input_root=bundle,
        encoder=encoder,
    )
    return {
        'tmp_path': tmp_path,
        'bundle': bundle,
        'desc_manifest': desc_manifest,
        'desc_dir': desc_dir,
        'engine': engine,
        'encoder': encoder,
        'service': MusaRetrievalService(engine),
    }


def test_catalog_status_and_service_retrieval(mcp_fixture):
    service: MusaRetrievalService = mcp_fixture['service']
    encoder: CountingEncoder = mcp_fixture['encoder']

    status = service.catalog_status()
    assert isinstance(status, CatalogStatus)
    assert status.catalog == 'proxy'
    assert status.candidate_count == 2
    assert status.encoder_loaded is True
    assert status.encoder_verified is False
    assert status.descriptors_loaded is True
    assert status.artifact_failure_count == 0

    # Constraint-only retrieval matches RetrievalEngine directly and uses annotated BPM.
    res_bass = service.retrieve(build_query(role='bass', lfer_min=0.5, top_k=5))
    assert isinstance(res_bass, McpRetrieveResponse)
    assert res_bass.ranking_score is None
    assert [r.sample_id for r in res_bass.results] == ['fsld:1']
    hit = res_bass.results[0]
    assert Path(hit.resolved_audio_path).is_absolute()
    assert Path(hit.resolved_audio_path).is_file()
    assert hit.effective_bpm == 120.0
    assert hit.effective_bpm_source == 'annotated'
    entry = hit.to_reaper_loop_entry(position_sec=4.0)
    assert entry.track_name == 'bass'
    assert entry.file_path == hit.resolved_audio_path
    assert entry.source_bpm == 120.0
    assert entry.position_sec == 4.0

    # Estimated BPM fallback when catalog BPM is None.
    res_drums = service.retrieve(build_query(role='drums'))
    assert [r.sample_id for r in res_drums.results] == ['fsld:2']
    assert res_drums.results[0].effective_bpm == 118.5
    assert res_drums.results[0].effective_bpm_source == 'estimated'

    # Warm encoder verification runs once across repeated semantic queries.
    res_hybrid = service.retrieve(build_query(text='warm bass', role='bass', top_k=2), use_bm25=True)
    assert res_hybrid.ranking_score == 'fused_score'
    assert res_hybrid.configuration_reference == 'musa:strict-hybrid-v1'
    assert service.catalog_status().encoder_verified is True
    calls_after_first = encoder.text_calls

    res_dense = service.retrieve(build_query(text='warm bass', role='bass', top_k=2), use_bm25=False)
    assert res_dense.ranking_score == 'dense_score'
    assert res_dense.configuration_reference == 'musa:strict-dense-v1'
    assert res_dense.results[0].bm25_score is None
    # Only the query text encoding ran on the second call; no re-verification prompt batch.
    assert encoder.text_calls == calls_after_first + 1


def test_zero_result_diagnostics_and_strict_errors(mcp_fixture):
    service: MusaRetrievalService = mcp_fixture['service']
    tmp_path: Path = mcp_fixture['tmp_path']

    # Impossible constraint never relaxes; returns zero results + complete diagnostics.
    empty = service.retrieve(build_query(role='bass', bpm_target=999.0, bpm_tolerance=0.0))
    assert empty.results == []
    assert empty.candidate_count == 2
    diag = {d.field: d for d in empty.diagnostics}
    assert diag['role'].passed == 1 and diag['role'].failed == 1
    assert diag['bpm'].passed == 0 and diag['bpm'].failed == 2

    # Invalid queries fail explicitly.
    with pytest.raises(ValueError, match='constraint'):
        build_query()
    with pytest.raises(ValueError):
        build_query(role='invalid-role')
    with pytest.raises(ValueError, match='reversed bounds'):
        build_query(lfer_min=0.8, lfer_max=0.2)

    # Text query without encoder fails explicitly.
    service.engine.encoder = None
    with pytest.raises(ValueError, match='requires an encoder'):
        service.retrieve(build_query(text='warm bass'))

    # Missing audio file on disk fails explicitly.
    (tmp_path / 'bass_loop.wav').unlink()
    with pytest.raises(ValueError, match='missing result audio'):
        service.retrieve(build_query(role='bass'))


def test_cli_startup_errors_are_actionable(tmp_path: Path, capsys):
    code = mcp_main(['--bundle', str(tmp_path / 'missing-bundle'), '--audio-root', str(tmp_path)])
    assert code == 2
    captured = capsys.readouterr()
    assert captured.out == ''
    err = json.loads(captured.err)
    assert 'error' in err and 'message' in err


def test_fastmcp_server_and_stdio_roundtrip(mcp_fixture):
    pytest.importorskip('mcp')
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    # In-process FastMCP tool registration check
    mcp_srv = build_mcp_server(mcp_fixture['service'])
    tool_names = sorted(t.name for t in mcp_srv._tool_manager.list_tools())
    assert tool_names == ['musa_catalog_status', 'musa_compose_plan', 'musa_retrieve']

    # Real subprocess stdio MCP protocol round-trip (constraint-only, no CLAP checkpoint needed)
    repo_src = str(Path(__file__).resolve().parents[1] / 'src')
    env = {**os.environ, 'PYTHONPATH': repo_src}
    params = StdioServerParameters(
        command=sys.executable,
        args=[
            '-m',
            'musa.mcp.server',
            '--bundle',
            str(mcp_fixture['bundle']),
            '--audio-root',
            str(mcp_fixture['tmp_path']),
            '--descriptor-manifest',
            str(mcp_fixture['desc_manifest']),
            '--descriptor-root',
            str(mcp_fixture['desc_dir']),
            '--descriptor-input-root',
            str(mcp_fixture['bundle']),
        ],
        env=env,
    )

    async def exercise_stdio():
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert sorted(t.name for t in tools.tools) == [
                    'musa_catalog_status',
                    'musa_compose_plan',
                    'musa_retrieve',
                ]

                status_res = await session.call_tool('musa_catalog_status', {})
                assert not status_res.isError
                status_payload = CatalogStatus.model_validate_json(status_res.content[0].text)
                assert status_payload.candidate_count == 2
                assert status_payload.descriptors_loaded is True
                assert status_payload.encoder_loaded is False

                bass_res = await session.call_tool('musa_retrieve', {'role': 'bass', 'top_k': 3})
                assert not bass_res.isError
                parsed = McpRetrieveResponse.model_validate_json(bass_res.content[0].text)
                assert [r.sample_id for r in parsed.results] == ['fsld:1']
                assert Path(parsed.results[0].resolved_audio_path).is_file()

                empty_res = await session.call_tool(
                    'musa_retrieve', {'role': 'bass', 'bpm_target': 999.0, 'bpm_tolerance': 0.0}
                )
                assert not empty_res.isError
                parsed_empty = McpRetrieveResponse.model_validate_json(empty_res.content[0].text)
                assert parsed_empty.results == []

                bad_res = await session.call_tool('musa_retrieve', {})
                assert bad_res.isError

                text_no_enc = await session.call_tool('musa_retrieve', {'text': 'warm bass'})
                assert text_no_enc.isError

    asyncio.run(exercise_stdio())
