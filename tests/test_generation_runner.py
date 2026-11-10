"""Offline execution tests; fake PCM is software evidence, never model evidence."""
import json
from pathlib import Path
import shutil

import numpy as np
import pytest

from musa.generated.artifacts import load_bundle
from musa.generated.models import Generator
from musa.generated.runner import initialize, execute, object_file, verify_pcm, writer
from musa.retrieval.contracts.artifacts import configuration_hash

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def run(tmp_path):
    root = tmp_path / 'collection'
    initialize(root, ROOT, 'test')
    environment = object_file(root, b'offline test environment', '.lock')
    generator = Generator(identifier='test-only', revision='test', checkpoint_sha256='a'*64,
        license_reference='test-only', environment=environment, configuration={},
        configuration_sha256=configuration_hash({}), device='cpu')
    return root, generator


def pcm(request):
    return np.full((100, 2), 1.5, dtype=np.float32), 100


def test_full_completion_no_replay_and_portability(run, tmp_path):
    root, generator = run
    calls = []
    def generate(request):
        calls.append(request.attempt_id)
        return pcm(request)
    assert execute(root, generator, generate, 48)['states']['usable'] == 48
    assert len(set(calls)) == 48
    assert execute(root, generator, generate, 48)['generator_calls'] == 0
    assert len(calls) == 48
    _, records = load_bundle(root / 'manifest.json')
    assert sum(r.kind == 'label' for r in records.values()) == 48*7
    assert all(r.value is None and not r.eligible for r in records.values() if r.kind == 'label')
    verify_pcm(root, records)
    copied = tmp_path / 'copy'
    shutil.copytree(root, copied)
    assert execute(copied, generator, generate, 48)['generator_calls'] == 0


@pytest.mark.parametrize('stage,expected', [('running_committed', 'interrupted_uncertain'),
    ('generated', 'interrupted_uncertain'), ('audio_published', 'interrupted_uncertain'),
    ('terminal_committed', 'usable')])
def test_interruption_commit_boundaries(run, stage, expected):
    root, generator = run
    def crash(point):
        if point == stage:
            raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        execute(root, generator, pcm, 1, hook=crash)
    calls = []
    execute(root, generator, lambda r: calls.append(r.attempt_id), 0)
    _, records = load_bundle(root / 'manifest.json')
    assert records['attempt-planned-001'].state == expected
    assert not calls
    execute(root, generator, pcm, 1)
    _, records = load_bundle(root / 'manifest.json')
    assert records['attempt-planned-001'].state == expected
    assert records['attempt-planned-002'].state == 'usable'


def test_failures_terminal(run):
    root, generator = run
    def failure(request):
        raise RuntimeError('test generation failure')
    execute(root, generator, failure, 1)
    execute(root, generator, lambda r: (np.full((2, 2), np.nan, dtype=np.float32), 10), 1)
    _, records = load_bundle(root / 'manifest.json')
    assert records['attempt-planned-001'].state == 'generation_failed'
    assert records['attempt-planned-002'].state == 'decode_failed'
    assert records['event-planned-001-1'].reason.endswith('test generation failure')
    execute(root, generator, pcm, 48)
    assert execute(root, generator, failure, 48)['generator_calls'] == 0


def test_changed_config_and_corruption(run):
    root, generator = run
    execute(root, generator, pcm, 1)
    changed = Generator(**{**generator.model_dump(), 'configuration': {'changed': True},
                          'configuration_sha256': configuration_hash({'changed': True})})
    with pytest.raises(ValueError, match='changed generator'):
        execute(root, changed, pcm, 1)
    _, records = load_bundle(root / 'manifest.json')
    audio = records['audio-planned-001']
    (root / audio.file.path).write_bytes(b'corrupt')
    with pytest.raises(ValueError, match='hash mismatch'):
        execute(root, generator, pcm, 1)


def test_lock_and_initialization(run):
    root, generator = run
    with writer(root):
        with pytest.raises(RuntimeError, match='another writer'):
            execute(root, generator, pcm, 1)
    with pytest.raises(FileExistsError):
        initialize(root, ROOT, 'test')
    with pytest.raises(ValueError):
        execute(root, generator, pcm, -1)


def test_failed_manifest_publish_leaves_old_snapshot(run, monkeypatch):
    import musa.generated.runner as runner
    root, generator = run
    original = runner.durable
    commits = 0
    def fail(path, data):
        nonlocal commits
        if path.name == 'manifest.json':
            commits += 1
            if commits == 3:
                raise OSError('injected commit failure')
        original(path, data)
    monkeypatch.setattr(runner, 'durable', fail)
    with pytest.raises(OSError):
        execute(root, generator, pcm, 1)
    _, records = load_bundle(root / 'manifest.json')
    assert records['attempt-planned-001'].state == 'running'
    monkeypatch.setattr(runner, 'durable', original)
    assert execute(root, generator, pcm, 0)['states']['interrupted_uncertain'] == 1


def test_cli_initialization_and_verification(tmp_path):
    import subprocess
    root = tmp_path / 'cli'
    for args in [('init', str(root), '--collection-id', 'cli'), ('verify', str(root))]:
        result = subprocess.run(['uv', 'run', 'python', 'scripts/generate_audio.py', *args],
                                cwd=ROOT, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)


def test_diagnostic_subset_and_unknown_id(run):
    root, generator = run
    with pytest.raises(ValueError, match='unknown selected'):
        execute(root, generator, pcm, 1, attempt_ids=['missing'])
    calls = []
    def generate(request):
        calls.append(request.attempt_id)
        return pcm(request)
    selected = ['planned-001', 'planned-013', 'planned-025', 'planned-037']
    assert execute(root, generator, generate, 4, attempt_ids=selected)['states']['usable'] == 4
    assert calls == selected
    assert execute(root, generator, generate, 4, attempt_ids=selected)['generator_calls'] == 0


def test_decode_roundtrip_failure(run, monkeypatch):
    import musa.generated.runner as runner
    root, generator = run
    monkeypatch.setattr(runner.sf, 'read', lambda *a, **k: (np.zeros((100, 2), dtype=np.float32), 100))
    assert execute(root, generator, pcm, 1)['states']['decode_failed'] == 1
