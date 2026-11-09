"""Software evidence only: fixtures do not establish classifier quality."""
import json
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
from pydantic import ValidationError
from musa.retrieval.contracts import Descriptors, configuration_hash, file_hash
from musa.retrieval.contracts.models import preferred_bpm
from musa.screening import Prediction, Producer, RolePrediction
from musa.screening.batch import predict_batch, load_predictions
from musa.screening.roles import DESCRIPTIONS, RoleScorer, configuration
from test_acoustics import sample


class Encoder:
    tokenizer_fingerprint = 'a'*64
    calls = 0
    fail = False
    interrupt = False

    def text(self, descriptions):
        assert tuple(descriptions) == DESCRIPTIONS
        return np.eye(4, 512, dtype=np.float32)

    def audio(self, waveform):
        self.calls += 1
        if self.interrupt:
            raise KeyboardInterrupt()
        if self.fail:
            raise RuntimeError('injected failure')
        return np.eye(1, 512, dtype=np.float32)


def setup(tmp_path):
    sf.write(tmp_path/'audio.wav', np.ones(1000)*.2, 48000)
    s = sample(tmp_path/'audio.wav')
    provenance = dict(source='fixture', reference='fixture', row=0, transformation='none')
    d = Descriptors(sample_id=s.sample_id, audio_sha256=s.audio_sha256, **{
        f: dict(value=None, failure_reason='fixture field failure', provenance=provenance)
        for f in ('estimated_bpm', 'lfer', 'spectral_centroid_hz', 'rms_mean')})
    e = Encoder()
    def producer():
        c = configuration(e)
        return Producer(configuration=c, configuration_sha256=configuration_hash(c), runtime={},
                        sample_manifest_sha256='b'*64, descriptor_manifest_sha256='c'*64)
    return s, d, e, producer


def test_schema_fixtures():
    root = Path(__file__).parent/'fixtures/screening'
    for path in root.glob('*.json'):
        if path.name.startswith('invalid'):
            with pytest.raises(ValidationError):
                RolePrediction.model_validate_json(path.read_text())
        else:
            r = RolePrediction.model_validate_json(path.read_text())
            assert RolePrediction.model_validate_json(r.model_dump_json()) == r


@pytest.mark.parametrize('value', [True, float('nan'), float('inf'), '0.1'])
def test_invalid_scores(value):
    row = RoleScorer(Encoder()).score(np.zeros(480000, np.float32)).model_dump()
    row['scores']['bass'] = value
    with pytest.raises(ValidationError):
        RolePrediction.model_validate(row)


def test_batch_cache_identity_failures(tmp_path):
    s, d, e, producer = setup(tmp_path)
    cache, out = tmp_path/'cache', tmp_path/'out'
    def run(ss=None, dd=None):
        return predict_batch(ss or [s], dd or [d], tmp_path, cache, out, e, producer())
    assert run()['computed'] == 1
    rows = load_predictions(out)
    assert rows[0].role.scores == dict(bass=1., drums=0., keys=0., lead=0.)
    assert rows[0].descriptors == d and rows[0].key_estimate.status == 'unsupported'
    assert Prediction.model_validate_json(rows[0].model_dump_json()) == rows[0]
    assert run()['cache_hits'] == 1
    s2 = s.model_copy(update={'sample_id':'fsld:2', 'source_sound_id':2})
    d2 = d.model_copy(update={'sample_id':'fsld:2'})
    assert run([s2, s], [d, d2])['cache_hits'] == 2
    assert [r.sample_id for r in load_predictions(out)] == ['fsld:2', 'fsld:1']
    for path in cache.glob('*.json'):
        path.write_text('{}')
    assert run()['computed'] == 1
    e.tokenizer_fingerprint = 'd'*64
    assert run()['computed'] == 1
    e.tokenizer_fingerprint = 'e'*64
    e.fail = True
    assert run()['failures'] == 1
    assert load_predictions(out)[0].descriptors == d
    e.fail = False
    assert run()['computed'] == 1
    e.tokenizer_fingerprint = 'f'*64
    e.interrupt = True
    previous = (out/'manifest.json').read_bytes()
    with pytest.raises(KeyboardInterrupt):
        run()
    assert (out/'manifest.json').read_bytes() == previous
    e.interrupt = False
    assert run()['computed'] == 1
    with pytest.raises(ValueError):
        run([s,s], [d])
    with pytest.raises(ValueError):
        run([s], [d.model_copy(update={'audio_sha256':'0'*64})])
    with pytest.raises(ValueError):
        configuration(e, 'unknown')
    annotated = s.memberships[0].model_copy(update={'bpm':120.})
    assert preferred_bpm(annotated, d) == (120., 'annotated')
    (tmp_path/'audio.wav').write_bytes(b'changed')
    with pytest.raises(ValueError, match='hash disagreement'):
        run()


def test_native_diagnostics_preserved(tmp_path):
    s, d, e, producer = setup(tmp_path)
    role = dict(scores=dict.fromkeys(('bass','drums','keys','lead')), status='failed',
                reason='failure', decision=None, score_semantics='cosine_similarity')
    p = Prediction(sample_id=s.sample_id, audio_sha256=s.audio_sha256, producer=producer(),
                   role=role, descriptors=d, native_diagnostics=dict(instrument_scores={'voice':.7},
                   vocabulary_reference='fixture-v1', legacy_sums={'other':1.2}, errors=['legacy error']))
    assert Prediction.model_validate_json(p.model_dump_json()).native_diagnostics == p.native_diagnostics


def test_partial_failure_and_interrupted_resume(tmp_path):
    s, d, e, producer = setup(tmp_path)
    sf.write(tmp_path/'second.wav', np.ones(2000)*.3, 48000)
    s2 = sample(tmp_path/'second.wav').model_dump()
    s2.update(sample_id='fsld:2', source_sound_id=2)
    s2['memberships'][0]['sample_id'] = 'fsld:2'
    from musa.retrieval.contracts import Sample
    s2 = Sample.model_validate(s2)
    d2 = d.model_copy(update={'sample_id':'fsld:2', 'audio_sha256':s2.audio_sha256})
    original = e.audio
    def interrupt_second(waveform):
        if e.calls == 1:
            raise KeyboardInterrupt()
        return original(waveform)
    e.audio = interrupt_second
    args = ([s,s2], [d2,d], tmp_path, tmp_path/'cache', tmp_path/'out', e, producer())
    with pytest.raises(KeyboardInterrupt):
        predict_batch(*args)
    assert not (tmp_path/'out/manifest.json').exists()
    e.audio = original
    e.fail = True
    result = predict_batch(*args)
    assert result['cache_hits'] == 1 and result['failures'] == 1
    rows = load_predictions(tmp_path/'out')
    assert rows[0].role.status == 'abstained' and rows[1].role.status == 'failed'
    assert rows[1].descriptors == d2
    e.fail = False
    assert predict_batch(*args)['computed'] == 1
