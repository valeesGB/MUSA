"""Numerical behavior and content-cache safety for the fixed CPU baseline."""
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf
from pydantic import ValidationError

from musa.retrieval.acoustics import FIELDS, configuration, extract, measure, run_batch
from musa.retrieval.contracts import ChromaMeasurement, Sample, file_hash, configuration_hash


@pytest.fixture(scope='module')
def config():
    return configuration()


def tone(hz, seconds=2, rate=22050):
    return np.sin(2*np.pi*hz*np.arange(int(seconds*rate))/rate)*0.5


def sample(path):
    provenance = dict(source='test', reference='test', row=0, transformation='none')
    return Sample(sample_id='fsld:1', source_sound_id=1, audio_sha256=file_hash(path), memberships=[dict(
        sample_id='fsld:1', catalog='proxy', row=0, legacy_id='1', audio_path=path.name,
        role='bass', bpm=None, key=None, text_tags='', labels={f: provenance for f in ('role','bpm','key')})])


def test_tones_mixture_and_scaling(config):
    low = measure(tone(100), config)
    high = measure(tone(2000), config)
    mix = measure(tone(100)+tone(2000), config)
    assert low['lfer']['value'] > .99
    assert high['lfer']['value'] < .01
    assert mix['lfer']['value'] == pytest.approx(.5, abs=.015)
    assert low['spectral_centroid_hz']['value'] == pytest.approx(100, abs=8)
    assert high['spectral_centroid_hz']['value'] == pytest.approx(2000, abs=15)
    assert low['rms_mean']['value'] == pytest.approx(.5/np.sqrt(2), abs=.01)
    a = measure(tone(440), config)
    b = measure(tone(440)*.2, config)
    assert np.argmax(a['chroma']['value']) == 9  # C-first A
    assert b['chroma']['value'] == pytest.approx(a['chroma']['value'], abs=1e-5)
    assert b['rms_mean']['value'] == pytest.approx(a['rms_mean']['value']*.2, rel=1e-6)
    assert b['lfer']['value'] == pytest.approx(a['lfer']['value'], abs=1e-8)


def test_clicks_silence_short_and_nonfinite(config):
    clicks = np.zeros(22050*12)
    clicks[::11025] = 1
    result = measure(clicks, config)
    assert result['estimated_bpm']['value'] == pytest.approx(120, abs=3)
    silence = measure(np.zeros(22050), config)
    assert silence['rms_mean']['value'] == 0
    assert all(silence[f]['failure_reason'] for f in FIELDS if f != 'rms_mean')
    short = measure(np.ones(10)*.2, config)
    assert short['rms_mean']['value'] > 0
    assert short['estimated_bpm']['failure_reason']
    for y in (np.array([]), np.array([np.nan]), np.array([np.inf])):
        with pytest.raises(ValueError):
            measure(y, config)


def test_cache_hash_config_corruption_resume_and_failures(tmp_path, config):
    path = tmp_path/'audio.wav'
    sf.write(path, tone(440), 22050, subtype='FLOAT')
    item = sample(path)
    cache = tmp_path/'cache'
    args = ([item], tmp_path, 'proxy', cache)
    records, metadata, stats = extract(*args, config)
    assert stats['computations'] == 1
    assert metadata[item.sample_id]['original_rate'] == 22050
    _, _, stats = extract(*args, config)
    assert stats['cache_hits'] == 1 and stats['computations'] == 0
    changed = dict(config, spectral=dict(config['spectral'], hop_length=256))
    assert extract(*args, changed)[2]['computations'] == 1
    entry_path = cache / configuration_hash(config) / (item.audio_sha256+'.json')
    # Corrupt complete entry must be recomputed, stray interrupted writes ignored.
    entry_path.write_text('{')
    (entry_path.parent/'.interrupted').write_text('partial')
    assert extract(*args, config)[2]['computations'] == 1
    entry_path = cache / configuration_hash(config) / (item.audio_sha256+'.json')
    payload = json.loads(entry_path.read_text())
    payload['measurements']['chroma'] = dict(value=None, failure_reason='transient failure')
    entry_path.write_text(json.dumps(payload))
    retried = extract(*args, config)
    assert retried[2]['computations'] == 1
    assert retried[0][0].chroma.value is not None
    assert retried[0][0].rms_mean == records[0].rms_mean
    # Verified bytes change: no stale cache hit, authoritative inputs must refresh.
    sf.write(path, tone(100), 22050)
    result, _, stats = extract(*args, config)
    assert stats['cache_hits'] == 0
    assert all(getattr(result[0], f).failure_reason for f in FIELDS)
    path.unlink()
    assert extract(*args, config)[2]['field_failures'] == 5
    path.write_bytes(b'not audio')
    corrupt = sample(path)
    assert extract([corrupt], tmp_path, 'proxy', cache, config)[2]['field_failures'] == 5
    sf.write(path, np.array([np.nan]), 22050, subtype='FLOAT')
    assert extract([sample(path)], tmp_path, 'proxy', cache, config)[2]['field_failures'] == 5


def test_stereo_cancellation_and_resampling(tmp_path, config):
    path = tmp_path/'stereo.wav'
    y = tone(440, rate=44100)
    sf.write(path, np.column_stack([y, -y]), 44100, subtype='FLOAT')
    item = sample(path)
    records, metadata, stats = extract([item], tmp_path, 'proxy', tmp_path/'cache', config)
    assert records[0].rms_mean.value == 0
    assert stats['field_failures'] == 4
    assert metadata[item.sample_id] == dict(original_rate=44100, original_channels=2,
                                           original_frames=88200, duration_seconds=2.0)
    sf.write(path, np.column_stack([y, y]), 44100, subtype='FLOAT')
    records, _, _ = extract([sample(path)], tmp_path, 'proxy', tmp_path/'cache', config)
    assert records[0].spectral_centroid_hz.value == pytest.approx(440, abs=10)


@pytest.mark.parametrize('values', [[0.0]*11, [0.0]*13, [-1.0]*12, [float('nan')]*12, [float('inf')]*12])
def test_chroma_contract(values):
    with pytest.raises(ValidationError):
        ChromaMeasurement(value=values, provenance=dict(source='test', reference='test', row=0, transformation='test'))


def test_batch_artifact_and_invalid_inputs(tmp_path):
    from musa.retrieval.contracts import Manifest, validate_artifact, write_table
    path = tmp_path/'audio.wav'
    sf.write(path, tone(440), 22050)
    item = sample(path)
    inputs = tmp_path/'inputs'
    inputs.mkdir()
    (inputs/'catalog.json').write_text('{}')
    root = tmp_path/'samples'
    root.mkdir()
    write_table([item], root/'samples.parquet')
    manifest = Manifest(kind='samples', output=dict(path='samples.parquet', sha256=file_hash(root/'samples.parquet')),
        inputs=[dict(path='catalog.json', sha256=file_hash(inputs/'catalog.json'))],
        sample_ids=[item.sample_id], audio_sha256=[item.audio_sha256], extraction_configuration={},
        configuration_sha256=configuration_hash({}), producer='test', code_version='test', preprocessing={}, shape=[1])
    source_manifest = root/'samples.manifest.json'
    source_manifest.write_text(manifest.model_dump_json())
    args = dict(sample_manifest=source_manifest, sample_root=root, input_root=inputs,
                audio_root=tmp_path, catalog='proxy', cache_dir=tmp_path/'cache', output_dir=tmp_path/'out',
                producer_revision='test')
    summary = run_batch(**args)
    assert summary['rows'] == 1 and summary['computations'] == 1
    result_manifest = Manifest.model_validate_json((tmp_path/'out/descriptors.manifest.json').read_text())
    records = validate_artifact(result_manifest, tmp_path/'out', samples=[item], input_root=root)
    assert records[0].chroma.value is not None
    assert run_batch(**args)['cache_hits'] == 1
    # Source preservation and per-field failures remain valid table rows.
    assert file_hash(path) == item.audio_sha256
    path.unlink()
    assert run_batch(**args)['field_failures'] == 5
    with pytest.raises(ValueError, match='protected'):
        run_batch(**dict(args, output_dir=root))
    (inputs/'catalog.json').write_text('{"changed":true}')
    with pytest.raises(ValueError, match='hash mismatch'):
        run_batch(**args)


def test_independent_field_failure(config, monkeypatch):
    import librosa
    def fail(*args, **kwargs):
        raise RuntimeError('simulated tempo error')
    monkeypatch.setattr(librosa.feature, 'tempo', fail)
    result = measure(tone(440), config)
    assert result['estimated_bpm']['failure_reason']
    assert all(result[f]['value'] is not None for f in FIELDS if f != 'estimated_bpm')


def test_interrupted_batch_resumes_and_duplicate_bytes_share_cache(tmp_path, config, monkeypatch):
    import musa.retrieval.acoustics as acoustics
    first = tmp_path/'first.wav'
    second = tmp_path/'second.wav'
    sf.write(first, tone(440), 22050)
    sf.write(second, tone(220), 22050)
    one = sample(first)
    payload = sample(second).model_dump()
    payload.update(sample_id='fsld:2', source_sound_id=2)
    payload['memberships'][0]['sample_id'] = 'fsld:2'
    two = Sample.model_validate(payload)
    original = acoustics.measure
    calls = 0
    def interrupted(*args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise KeyboardInterrupt('simulated interrupted batch')
        return original(*args, **kwargs)
    monkeypatch.setattr(acoustics, 'measure', interrupted)
    cache = tmp_path/'cache'
    with pytest.raises(KeyboardInterrupt):
        extract([one, two], tmp_path, 'proxy', cache, config)
    monkeypatch.setattr(acoustics, 'measure', original)
    records, _, stats = extract([one, two], tmp_path, 'proxy', cache, config)
    assert stats['cache_hits'] == 1 and stats['computations'] == 1
    assert len(records) == 2
    payload = one.model_dump()
    payload.update(sample_id='fsld:3', source_sound_id=3)
    payload['memberships'][0]['sample_id'] = 'fsld:3'
    duplicate = Sample.model_validate(payload)
    records, _, stats = extract([one, duplicate], tmp_path, 'proxy', cache, config)
    assert stats['cache_hits'] == 2 and stats['computations'] == 0
    assert [r.sample_id for r in records] == ['fsld:1', 'fsld:3']
    assert records[0].rms_mean.provenance.row == 0
    assert records[1].rms_mean.provenance.row == 1
    for entry in cache.rglob('*.json'):
        assert 'sample_id' not in entry.read_text() and 'provenance' not in entry.read_text()
