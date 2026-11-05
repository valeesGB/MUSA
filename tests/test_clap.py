"""CLAP preprocessing, selection and portable artifact safety without model downloads."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from musa.retrieval import clap
from musa.retrieval.contracts import Sample, file_hash

spec = importlib.util.spec_from_file_location('validate_clap', Path(__file__).parents[1]/'scripts/validate_clap.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def sample(path, number, role):
    sid = f'fsld:{number}'
    provenance = dict(source='test', reference='test', row=0, transformation='none')
    return Sample(sample_id=sid, source_sound_id=number, audio_sha256=file_hash(path), memberships=[dict(
        sample_id=sid, catalog='proxy', row=number, legacy_id=str(number), audio_path=path.name,
        role=role, bpm=None, key=None, text_tags='', labels={f: provenance for f in ('role','bpm','key')})])


def test_preprocessing_boundaries_and_quantization():
    n = clap.CLIP_SAMPLES
    # Exact length remains untouched apart from documented int16 quantization.
    source = np.linspace(-2, 2, n, dtype=np.float32)
    expected = (np.clip(source, -1, 1)*32767).astype(np.int16).astype(np.float32)/32767
    assert np.array_equal(clap.prepare_waveform(source, 48000), expected)
    short = np.full(n-1, .5, dtype=np.float32)
    result = clap.prepare_waveform(short, 48000)
    assert result[-1] == 0 and result[-2] > 0
    long = np.linspace(-1, 1, n+3, dtype=np.float32)
    expected = (long*32767).astype(np.int16).astype(np.float32)/32767
    assert np.array_equal(clap.prepare_waveform(long, 48000), expected[1:1+n])
    tiny = clap.prepare_waveform(np.array([-.5, .5, 1], dtype=np.float32), 48000)
    assert tiny.shape == (n,) and tiny.dtype == np.float32
    assert np.array_equal(tiny[:3], tiny[3:6])
    stereo = np.column_stack((np.ones(240000), -np.ones(240000)))
    assert not clap.prepare_waveform(stereo, 24000).any()
    assert np.array_equal(source, np.linspace(-2, 2, n, dtype=np.float32))


@pytest.mark.parametrize('audio,rate', [(np.array([]),48000),(np.array([np.nan]),48000),
    (np.array([np.inf]),48000),(np.ones((1,1,1)),48000),(np.ones(5),0)])
def test_invalid_audio(audio, rate):
    with pytest.raises(ValueError):
        clap.prepare_waveform(audio, rate)


def test_hash_snapshot_and_corrupt_audio(tmp_path):
    path = tmp_path/'a.wav'
    sf.write(path, np.ones(10), 48000)
    assert clap.read_audio(path, file_hash(path))[2] == 10
    with pytest.raises(ValueError, match='hash mismatch'):
        clap.read_audio(path, '0'*64)
    path.write_bytes(b'not audio')
    with pytest.raises(sf.LibsndfileError):
        clap.read_audio(path, file_hash(path))


def test_selection_coverage_and_order(tmp_path):
    samples = []
    for index, role in enumerate(('bass','drums','keys','lead')):
        for offset, frames in enumerate((9, 11)):
            path = tmp_path/f'{index}-{offset}.wav'
            sf.write(path, np.zeros(frames), 1)
            samples.append(sample(path, 1+index*2+offset, role))
    selected, evidence = clap.select_proxy(list(reversed(samples)), tmp_path)
    assert selected == list(reversed(samples))
    assert [r['sample_id'] for r in evidence] == [s.sample_id for s in selected]
    extra = samples[0].model_copy(update={'sample_id':'fsld:99', 'source_sound_id':99})
    selected2, _ = clap.select_proxy([extra]+samples, tmp_path)
    assert selected2 == samples
    with pytest.raises(ValueError, match='coverage'):
        clap.select_proxy(samples[:-1], tmp_path)
    with pytest.raises(ValueError, match='duplicate'):
        clap.select_proxy(samples+samples, tmp_path)


@pytest.mark.parametrize('bad', ['zero','nan','inf','shape','norm'])
def test_invalid_embeddings(bad):
    array = np.ones((2,512), dtype=np.float32)/np.sqrt(512)
    if bad == 'zero': array[0] = 0
    if bad == 'nan': array[0,0] = np.nan
    if bad == 'inf': array[0,0] = np.inf
    if bad == 'shape': array = array[:,:500]
    if bad == 'norm': array *= 2
    with pytest.raises(ValueError):
        clap.unit_vectors(array, rows=2)


def test_configuration_and_comparison(tmp_path):
    config = clap.settings()
    config['fusion'] = True
    with pytest.raises(ValueError, match='incompatible'):
        clap.require_settings(config)
    with pytest.raises(ValueError, match='SHA-256'):
        path = tmp_path/'ckpt'; path.write_bytes(b'bad checkpoint')
        clap.ClapEncoder(path)
    values = np.eye(512, dtype=np.float32)[:4]
    assert clap.compare_vectors(values, values)['passed']
    assert not clap.compare_vectors(values, values[::-1])['passed']


class FakeEncoder:
    """Known vectors isolate the export/verification contract from neural inference."""
    tokenizer_fingerprint = 'test-tokenizer'
    def __init__(self, *args, **kwargs): pass
    def metadata(self): return {'tokenizer_fingerprint': self.tokenizer_fingerprint}
    def text(self, prompts): return np.eye(512, dtype=np.float32)[:len(prompts)]
    def audio(self, waveform): return np.eye(512, dtype=np.float32)[:1]


@pytest.fixture
def bundle(tmp_path, monkeypatch):
    path = tmp_path/'source.wav'
    sf.write(path, np.ones(100), 48000)
    item = sample(path, 1, 'bass')
    evidence = [dict(sample_id=item.sample_id, audio_sha256=item.audio_sha256, path=path.name)]
    monkeypatch.setattr(runner, 'select_proxy', lambda *args: ([item], evidence))
    monkeypatch.setattr(runner, 'adapt_audited_catalogs', lambda *args: [item])
    monkeypatch.setattr(runner, 'audit_fingerprints', lambda *args: [])
    monkeypatch.setattr(runner, 'ClapEncoder', FakeEncoder)
    root = tmp_path/'bundle'
    runner.export_bundle(path, root, tmp_path, tmp_path, 'cpu')
    return root


def test_bundle_roundtrip_and_cpu_compatibility(bundle):
    report, samples, matrix, text = runner.load_bundle(bundle)
    assert report['acceptance'] == 'pending_gpu'
    assert matrix.shape == (1,512) and text.shape == (4,512)
    assert samples[0].sample_id == 'fsld:1'
    assert runner.verify_cpu(Path('unused'), bundle)['agreement']['passed']


@pytest.mark.parametrize('damage', ['audio','manifest','settings','text','tokenizer','version'])
def test_bundle_rejects_damage(bundle, damage):
    path = bundle/'validation.json'
    report = json.loads(path.read_text())
    if damage == 'audio': (bundle/'audio.npy').write_bytes(b'corrupt')
    if damage == 'manifest':
        manifest = bundle/'audio.manifest.json'
        data = json.loads(manifest.read_text()); data['sample_ids'] = ['fsld:2']
        manifest.write_text(json.dumps(data))
        for row in report['files']:
            if row['path'] == manifest.name: row['sha256'] = file_hash(manifest)
    if damage == 'settings': report['configuration']['fusion'] = True
    if damage == 'text': report['text_vectors'][0] = [0]*512
    if damage == 'tokenizer': report['environment']['tokenizer_fingerprint'] = 'other'
    if damage == 'version': report['schema_version'] = 'future'
    path.write_text(json.dumps(report))
    with pytest.raises(ValueError):
        runner.verify_cpu(Path('unused'), bundle)


def test_compare_bundles(bundle):
    assert runner.compare_bundles(bundle, bundle)['audio']['passed']


def test_gpu_readiness_failure_prevents_output(tmp_path, monkeypatch):
    def fail():
        raise ValueError('GPU unavailable')
    monkeypatch.setattr(runner, 'gpu_readiness', fail)
    with pytest.raises(ValueError, match='GPU unavailable'):
        runner.export_bundle(tmp_path/'unused', tmp_path/'output', tmp_path, tmp_path, 'cuda:0')
    assert not (tmp_path/'output').exists()
