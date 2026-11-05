import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest
import soundfile as sf
from test_clap import sample, FakeEncoder
from musa.retrieval.contracts import Query, Response
from musa.retrieval.dense import extract_embeddings
from musa.retrieval.engine import RetrievalEngine
from musa.retrieval.cli import main


@pytest.fixture
def engine(tmp_path):
    audio = tmp_path/'a.wav'
    sf.write(audio, np.ones(100), 48000)
    samples = [sample(audio, 2, 'bass'), sample(audio, 1, 'bass')]
    bundle = tmp_path/'bundle'
    extract_embeddings(samples, bundle, tmp_path, FakeEncoder())
    return RetrievalEngine(bundle, tmp_path, encoder=FakeEncoder())


def test_python_cli_equivalence_and_schema(engine, capsys):
    query = Query(role='bass', top_k=1)
    expected = engine.retrieve(query)
    assert expected.candidate_count == 2
    assert [r.sample_id for r in expected.results] == ['fsld:1']
    assert expected.ranking_score is None
    path = engine.bundle.parent/'query.json'
    path.write_text(query.model_dump_json())
    assert main(['--bundle', str(engine.bundle), '--audio-root', str(engine.bundle.parent), '--query', str(path)]) == 0
    actual = Response.model_validate_json(capsys.readouterr().out)
    assert actual == expected
    completed = subprocess.run([sys.executable, '-m', 'musa.retrieval.cli', '--bundle', str(engine.bundle),
        '--audio-root', str(engine.bundle.parent), '--query', '-'], input=query.model_dump_json(),
        text=True, capture_output=True, env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parents[1]/"src")})
    assert completed.returncode == 0
    assert Response.model_validate_json(completed.stdout) == expected


def test_text_modes_empty_and_encoder(engine):
    q = Query(text='bass', role='bass', top_k=1)
    vector = engine.encode_query(q)
    result = engine.retrieve(q, query_vector=vector)
    assert Response.model_validate_json(result.model_dump_json()) == result
    assert result.ranking_score == 'fused_score'
    assert result.results[0].fused_score == 2/61
    dense = engine.retrieve(q, query_vector=vector, use_bm25=False)
    assert dense.ranking_score == 'dense_score'
    assert dense.results[0].bm25_score is dense.results[0].fused_score is None
    assert engine.retrieve(Query(role='drums')).results == []
    assert engine.retrieve(Query(lfer={'lower':.9})).diagnostics[0].missing == 2
    engine.encoder = None
    with pytest.raises(ValueError, match='requires an encoder'): engine.encode_query(q)
    engine._encoder_verified = False
    bad = FakeEncoder(); bad.tokenizer_fingerprint = 'wrong'; engine.encoder = bad
    with pytest.raises(ValueError, match='tokenizer'): engine.encode_query(q)


def test_errors_are_actionable(engine, capsys):
    path = engine.bundle.parent/'q.json'
    args = ['--bundle', str(engine.bundle), '--audio-root', str(engine.bundle.parent), '--query', str(path)]
    for payload, message in [('{}', 'constraint'), ('{"role":"invalid"}', 'role'),
                              ('{"text":"bass"}', '--checkpoint')]:
        path.write_text(payload)
        assert main(args) == 2
        capture = capsys.readouterr()
        assert capture.out == ''
        assert message in json.loads(capture.err)['message']
    path.write_text('{"text":"bass"}')
    assert main(args + ['--checkpoint', str(engine.bundle/'missing.pt')]) == 2
    capture = capsys.readouterr()
    assert capture.out == ''
    assert 'missing.pt' in json.loads(capture.err)['message']
    (engine.bundle.parent/'a.wav').unlink()
    with pytest.raises(ValueError, match='missing result audio'): engine.retrieve(Query(role='bass'))
    with pytest.raises(OSError): RetrievalEngine(engine.bundle/'absent', engine.bundle.parent)
    (engine.bundle/'audio.npy').write_bytes(b'bad')
    with pytest.raises(ValueError, match='hash'): RetrievalEngine(engine.bundle, engine.bundle.parent)
