"""Collection audits use synthetic fixtures, never independent musical labels."""
import json

import numpy as np
import pytest

from scripts.audit_generated_collection import audit
from musa.generated.analysis import process
from musa.generated.artifacts import load_bundle
from musa.generated.runner import execute
from test_generated_analysis import bundle


def test_reconcile_partial_analysis_duplicates_and_unresolved(bundle):
    root, cache, encoder = bundle
    report = audit(root)
    assert report['terminal_outcomes'] == 2 and not report['complete']
    assert report['states']['scheduled'] == 46
    assert report['semantic_dispositions'] == dict(unassessed=48, accepted=0, uncertain=0, rejected=0)
    assert report['role_prediction_coverage']['missing'] == 2
    process(root, cache, encoder)
    report = audit(root)
    assert report['latest_label_coverage']['role'] == {'unresolved': 2}
    assert report['latest_label_coverage']['bpm'] == {'failed': 2}
    assert report['role_prediction_coverage']['abstained'] == 2
    assert len(report['byte_duplicate_groups']) == 1


def test_missing_attempt_and_corrupt_audio(bundle):
    root, _, _ = bundle
    manifest, rows = load_bundle(root/'manifest.json')
    audio = next(r for r in rows.values() if r.kind == 'audio')
    path = root/audio.file.path
    original = path.read_bytes()
    path.write_bytes(b'corrupt')
    with pytest.raises(ValueError, match='hash mismatch'):
        audit(root)
    path.write_bytes(original)
    raw = json.loads((root/'manifest.json').read_text())
    del raw['records']['attempt-planned-048']
    (root/'manifest.json').write_text(json.dumps(raw))
    with pytest.raises(ValueError, match='all planned'):
        audit(root)


def test_terminal_failures_and_connected_families(bundle):
    root, cache, encoder = bundle
    _, rows = load_bundle(root/'manifest.json')
    generator = rows['attempt-planned-001'].generator
    def output(request):
        if request.attempt_id == 'planned-048':
            raise RuntimeError('test terminal failure')
        return np.zeros((1000, 2), np.float32), 48000
    execute(root, generator, output, 48)
    process(root, cache, encoder)
    report = audit(root)
    assert report['complete'] and report['terminal_outcomes'] == 48
    assert report['states']['generation_failed'] == 1
    assert report['attempts'][-1]['events'][-1]['reason'] == 'RuntimeError: test terminal failure'
    assert len(report['analysis_groups']) == 1
    assert len(report['analysis_groups'][0]['family_ids']) == 24
    assert sum(report['latest_label_coverage']['role'].values()) == 47
