"""All observations here are test-only software fixtures, never acquired labels."""
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from musa.generated.analysis import process, import_reviews, POLICY
from musa.generated.listening import convert_responses, empty_response
from musa.generated.artifacts import load_bundle
from musa.generated.models import Generator, Annotation, Review
from musa.generated.runner import initialize, execute, object_file
from musa.retrieval.contracts import configuration_hash, file_hash
from test_screening import Encoder as BaseEncoder


class Encoder(BaseEncoder):
    def metadata(self):
        return {'test_only': True}


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    root = tmp_path / 'bundle'
    initialize(root, Path(__file__).resolve().parents[1], 'test-analysis')
    env = object_file(root, b'test only', '.lock')
    generator = Generator(identifier='test', revision='test', checkpoint_sha256='a'*64,
        license_reference='test-only', environment=env, configuration={},
        configuration_sha256=configuration_hash({}), device='cpu')
    # Normalize only the test WAV's container timestamp so duplicates are reliable
    # even when the two fake writes straddle a wall-clock second. PCM is unchanged.
    from musa.generated import runner
    original_object = runner.object_file
    def test_object(root, data, suffix):
        if suffix == '.wav':
            offset = data.find(b'PEAK')
            if offset >= 0:
                data = data[:offset+12] + bytes(4) + data[offset+16:]
        return original_object(root, data, suffix)
    monkeypatch.setattr(runner, 'object_file', test_object)
    # Byte duplicates deliberately retain different synthetic IDs.
    execute(root, generator, lambda r: (np.zeros((1000, 2), np.float32), 48000), 2)
    return root, tmp_path / 'cache', Encoder()


def test_partial_failure_scores_replay_copy(bundle, tmp_path):
    root, cache, encoder = bundle
    stats = process(root, cache, encoder)
    assert stats['originals'] == 2 and stats['descriptor_failures'] == 8
    _, rows = load_bundle(root/'manifest.json')
    predictions = [r for r in rows.values() if r.kind == 'prediction']
    assert len(predictions) == 2
    assert len({p.sample_id for p in predictions}) == 2
    for prediction in predictions:
        assert prediction.role.scores == dict(bass=1., drums=0., keys=0., lead=0.)
        assert prediction.role.decision is None and prediction.role.generated_domain_validation_receipt is None
        assert prediction.key_estimate.status == 'unsupported'
    before = file_hash(root/'manifest.json')
    assert process(root, cache, encoder)['role_hits'] == 2
    assert file_hash(root/'manifest.json') == before
    copied = tmp_path/'copied'
    shutil.copytree(root, copied)
    process(copied, cache, encoder)
    assert file_hash(copied/'manifest.json') == before
    audio = next(r for r in rows.values() if r.kind == 'audio')
    (root/audio.file.path).write_bytes(b'corrupt')
    with pytest.raises(ValueError, match='hash mismatch'):
        process(root, cache, encoder)


def test_interruption_and_configuration_invalidation(bundle):
    root, cache, encoder = bundle
    before = file_hash(root/'manifest.json')
    def crash(stage):
        if stage == 'before_commit':
            raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        process(root, cache, encoder, hook=crash)
    assert file_hash(root/'manifest.json') == before
    assert process(root, cache, encoder)['role_hits'] == 2
    encoder.tokenizer_fingerprint = 'b'*64
    assert process(root, cache, encoder)['role_hits'] == 1  # second duplicate shares new cache
    encoder.fail = True
    encoder.tokenizer_fingerprint = 'c'*64
    assert process(root, cache, encoder)['role_failures'] == 2


def observations(root, *, disposition='accepted', disagreement=False):
    _, rows = load_bundle(root/'manifest.json')
    audio = next(r for r in rows.values() if r.kind == 'audio')
    resource = object_file(root, b'TEST ONLY resources; no real participant', '.txt')
    policy = object_file(root, POLICY.read_bytes(), '.json')
    base = dict(sample_id=audio.sample_id, audio_id=audio.record_id, audio_sha256=audio.file.sha256)
    a = Annotation(record_id='test-observation-a', **base, field='bpm', value=100.,
        observer='test-only-a', method='test-only', resource_addendum=resource,
        observed_at=datetime.now(timezone.utc), audio_only=True, state='known', raw_observation='TEST ONLY 100 BPM')
    b = a.model_copy(update={'record_id':'test-observation-b', 'observer':'test-only-b', 'value':120. if disagreement else 100.})
    review = Review(record_id='test-review', **base, annotation_ids=[a.record_id, b.record_id],
        reviewer='test-only', reviewed_at=datetime.now(timezone.utc), policy=policy,
        disposition=disposition, reason='TEST ONLY review')
    return [r.model_dump(mode='json') for r in (a, b, review)], audio


@pytest.mark.parametrize('disposition,disagreement,state', [('accepted',False,'independent'), ('accepted',True,'unresolved'), ('rejected',False,'unresolved')])
def test_reviews_and_history(bundle, disposition, disagreement, state):
    root, cache, encoder = bundle
    process(root, cache, encoder)
    incoming, audio = observations(root, disposition=disposition, disagreement=disagreement)
    import_reviews(root, incoming)
    before = file_hash(root/'manifest.json')
    import_reviews(root, incoming)
    assert file_hash(root/'manifest.json') == before
    _, rows = load_bundle(root/'manifest.json')
    labels = sorted((r for r in rows.values() if r.kind == 'label' and r.audio_id == audio.record_id and r.field == 'bpm'), key=lambda r:r.version)
    assert labels[-1].state == state
    assert [r.version for r in labels] == list(range(1,len(labels)+1))
    if state == 'independent':
        encoder.tokenizer_fingerprint = 'd'*64
        process(root, cache, encoder)
        _, after = load_bundle(root/'manifest.json')
        assert after[labels[-1].record_id] == labels[-1]
        assert max(r.version for r in after.values() if r.kind == 'label' and r.audio_id == audio.record_id and r.field == 'bpm') == labels[-1].version


def test_missing_resources_and_mismatched_hash(bundle):
    root, cache, encoder = bundle
    incoming, _ = observations(root)
    incoming[0]['audio_sha256'] = 'f'*64
    with pytest.raises(ValueError, match='audio-hash join'):
        import_reviews(root, incoming)
    incoming, _ = observations(root)
    (root/incoming[0]['resource_addendum']['path']).unlink()
    with pytest.raises(OSError):
        import_reviews(root, incoming)


def test_blinded_fixture_conversion_and_conflicting_review(bundle):
    root, cache, encoder = bundle
    process(root, cache, encoder)
    _, records = load_bundle(root/'manifest.json')
    audios = [r for r in records.values() if r.kind == 'audio']
    mapping = {'items': [dict(opaque_id=f'clip-{i:016x}', source_sample_id=a.sample_id,
        source_audio_id=a.record_id, sha256=a.file.sha256) for i, a in enumerate(audios, 1)]}
    resource = object_file(root, b'TEST ONLY annotation resource addendum', '.json')
    resource_ref = {'path': resource.path, 'sha256': resource.sha256}
    converted = []
    for index, observer in enumerate(('test-listener-a', 'test-listener-b'), 1):
        response = empty_response(mapping['items'][0]['opaque_id'])
        response['observed_at'] = '2026-11-09T12:00:00+00:00'
        role = response['observations']['role']
        role['state'] = 'known'
        role['presence'] = {'bass': 'present', 'drums': 'absent', 'keys': 'absent', 'lead': 'unknown'}
        response['observations']['instrument'].update(description='bass guitar', state='known')
        response['observations']['bpm'].update(value=100. if index == 1 else 120., state='known')
        response['observations']['key'].update(value=None, state='unknown')
        converted.extend(convert_responses([response], mapping, resource_ref, observer, 'fixture-audio-only'))
    annotations = [row for row in converted if row['field'] == 'bpm']
    audio = audios[0]
    review = Review(record_id='fixture-listening-disagreement-review', sample_id=audio.sample_id,
        audio_id=audio.record_id, audio_sha256=audio.file.sha256,
        annotation_ids=[row['record_id'] for row in annotations], reviewer='fixture-adjudicator',
        reviewed_at=datetime.now(timezone.utc), policy=object_file(root, POLICY.read_bytes(), '.json'),
        disposition='accepted', reason='TEST ONLY: conflicting fixture observations remain unresolved')
    import_reviews(root, converted + [review.model_dump(mode='json')])
    _, after = load_bundle(root/'manifest.json')
    latest = max((r for r in after.values() if r.kind == 'label' and r.audio_id == audio.record_id and r.field == 'bpm'), key=lambda r:r.version)
    assert latest.state == 'unresolved' and latest.value is None


def test_success_cache_corruption_and_automatic_supersession(bundle, monkeypatch):
    root, cache, encoder = bundle
    from musa.generated import analysis
    calls = []
    def numerical(wave, config):
        calls.append(True)
        return {f: dict(value=v, failure_reason=None) for f,v in dict(
            estimated_bpm=123., lfer=.2, spectral_centroid_hz=440., rms_mean=1.5,
            chroma=[0.]*12).items()}
    monkeypatch.setattr(analysis.acoustics, 'measure', numerical)
    first = process(root, cache, encoder)
    assert first['descriptor_hits'] == 1 and len(calls) == 1
    before = file_hash(root/'manifest.json')
    assert process(root, cache, encoder)['descriptor_hits'] == 2
    assert file_hash(root/'manifest.json') == before
    entry = next(cache.rglob('*.descriptors.json'))
    entry.write_text('{}')
    assert process(root, cache, encoder)['descriptor_hits'] == 1
    assert file_hash(root/'manifest.json') == before
    _, rows = load_bundle(root/'manifest.json')
    descriptors = [r for r in rows.values() if r.kind == 'descriptors']
    assert descriptors[0].preprocessing['acoustics']['centroid']['unit'] == 'Hz'
    assert descriptors[0].preprocessing['acoustics']['rms']['unit'] == 'linear amplitude'
    assert descriptors[0].estimated_bpm.value == 123.
    assert descriptors[0].rms_mean.value == 1.5
    encoder.tokenizer_fingerprint = 'f'*64
    process(root, cache, encoder)
    _, rows = load_bundle(root/'manifest.json')
    for audio in (r for r in rows.values() if r.kind == 'audio'):
        labels = [r for r in rows.values() if r.kind == 'label' and r.audio_id == audio.record_id and r.field == 'rms_mean']
        assert sorted(r.version for r in labels) == [1,2,3]
        # Unsupported fields have unchanged evidence and gain no extra version.
        assert len([r for r in rows.values() if r.kind == 'label' and r.audio_id == audio.record_id and r.field == 'key']) == 2
