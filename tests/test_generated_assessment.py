"""Automatic reports preserve evidence and never manufacture reference accuracy."""
import json
from pathlib import Path

import numpy as np
import pytest

from scripts.report_generated_assessment import assess, export
from musa.generated.analysis import process
from musa.generated.artifacts import load_bundle
from musa.generated.runner import execute
from musa.retrieval.contracts import file_hash
from test_generated_analysis import bundle


def snapshot(root):
    return {str(p.relative_to(root)): file_hash(p) for p in root.rglob('*')
            if p.is_file() and p.name != '.writer.lock'}


def test_complete_failure_history_and_repeatability(bundle, tmp_path):
    root, cache, encoder = bundle
    _, records = load_bundle(root/'manifest.json')
    generator = records['attempt-planned-001'].generator
    def generate(request):
        if request.attempt_id == 'planned-048':
            raise RuntimeError('fixture failure')
        return np.zeros((1000, 2), np.float32), 48000
    execute(root, generator, generate, 48)
    process(root, cache, encoder)
    before = snapshot(root)
    output = tmp_path/'report'
    report = export(root, output)
    first = snapshot(output)
    assert export(root, output) == report
    assert snapshot(output) == first and snapshot(root) == before
    assert report['complete'] and report['technical_yield']['usable'] == 47
    assert report['states']['generation_failed'] == 1
    assert len(report['attempts']) == 48 and report['byte_duplicate_groups']
    assert report['latest_label_coverage']['role'] == {'unresolved': 47}
    assert all(v == dict(status='not_assessed', reason='no_independent_reference')
               for v in report['reference_metrics'].values())
    prediction = next(r for r in report['attempts'][0]['evidence_history'] if r['kind'] == 'prediction')
    assert set(prediction['role']['scores']) == {'bass', 'drums', 'keys', 'lead'}
    assert prediction['role']['generated_domain_validation_receipt'] is None
    assert prediction['producer']['configuration_sha256']
    with pytest.raises(ValueError, match='outside'):
        export(root, root/'report')


def test_missing_evidence_tampering_invalid_domain(bundle):
    root, cache, encoder = bundle
    assert not assess(root)['complete']
    process(root, cache, encoder)
    _, records = load_bundle(root/'manifest.json')
    audio = next(r for r in records.values() if r.kind == 'audio')
    path = root/audio.file.path
    original = path.read_bytes()
    path.write_bytes(b'bad')
    with pytest.raises(ValueError, match='hash mismatch'):
        assess(root)
    path.write_bytes(original)
    manifest_path = root/'manifest.json'
    manifest = json.loads(manifest_path.read_bytes())
    descriptor = next(r for r in records.values() if r.kind == 'descriptors')
    ref = manifest['records'][descriptor.record_id]
    path = root/ref['path']
    raw = json.loads(path.read_bytes())
    raw['lfer']['value'] = 2.0
    raw['lfer']['failure_reason'] = None
    path.write_text(json.dumps(raw))
    ref['sha256'] = file_hash(path)
    manifest_path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        assess(root)
