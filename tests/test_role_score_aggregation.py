"""Role sums preserve native evidence, overlap, unsupported roles and failures."""
import copy
import hashlib
import json

import pytest

from musa.screening import aggregate_role_scores, load_role_mapping, role_mapping_hash
from scripts.aggregate_classifier_roles import export_roles


def fixture():
    mapping = load_role_mapping()
    labels = sorted({label for group in mapping['roles'].values() for label in group}) + ['computer', 'sampler']
    return mapping, labels, [0.] * len(labels)


def test_raw_sums_exceed_one_without_normalizing_or_clipping():
    mapping, labels, scores = fixture()
    for label, score in [('guitar', .8), ('electricguitar', .7), ('piano', .9), ('electricpiano', .6), ('computer', .4)]:
        scores[labels.index(label)] = score
    r = aggregate_role_scores(labels, scores)
    assert r['role_scores']['lead'] == pytest.approx(1.5)
    assert r['role_scores']['keys'] == pytest.approx(1.5)
    assert r['role_scores']['bass'] == 0
    assert r['role_scores']['fx'] is r['role_scores']['other'] is None
    assert r['contributions']['lead']['electricguitar'] == .7
    assert r['unmapped_scores'] == {'computer': .4, 'sampler': 0.}
    assert not r['validated_for_musa_roles']


def test_native_label_order_cannot_change_role_scores():
    _, labels, _ = fixture()
    scores = [i / len(labels) for i in range(len(labels))]
    a = aggregate_role_scores(labels, scores)
    b = aggregate_role_scores(list(reversed(labels)), list(reversed(scores)))
    assert a['role_scores'] == b['role_scores']
    assert a['contributions'] == b['contributions']


def test_explicit_cross_role_overlap_and_mapping_hash():
    mapping, labels, scores = fixture()
    original = role_mapping_hash(mapping)
    mapping['roles']['lead'].append('piano')
    mapping['version'] = 'test-shared-pitched-label'
    scores[labels.index('piano')] = .8
    r = aggregate_role_scores(labels, scores, mapping=mapping)
    assert r['role_scores']['keys'] == r['role_scores']['lead'] == .8
    assert r['mapping_sha256'] != original
    assert r['mapping_sha256'] == role_mapping_hash(copy.deepcopy(mapping))


def test_native_failure_never_becomes_zero_role_evidence():
    _, labels, _ = fixture()
    r = aggregate_role_scores(labels, None, error='decode failed')
    assert all(value is None for value in r['role_scores'].values())
    assert r['error'] == 'decode failed'
    assert all(value is None for group in r['contributions'].values() for value in group.values())


@pytest.mark.parametrize('mutation', ['nan','inf','negative','over_one','boolean','string','shape','duplicate','missing','error','missing_error'])
def test_invalid_native_evidence_rejected(mutation):
    _, labels, scores = fixture()
    error = None
    if mutation in ['nan','inf','negative','over_one','boolean','string']:
        scores[0] = dict(nan=float('nan'),inf=float('inf'),negative=-.1,over_one=1.1,boolean=True,string='0.2')[mutation]
    elif mutation == 'shape': scores.pop()
    elif mutation == 'duplicate': labels[-1] = labels[0]
    elif mutation == 'missing': labels[0] = 'not-the-expected-label'
    elif mutation == 'error': error = 'failed with numeric scores'
    else: scores = None
    with pytest.raises(ValueError):
        aggregate_role_scores(labels, scores, error=error)


def test_mapping_rejects_accidental_double_counting_and_undeclared_roles():
    mapping, labels, scores = fixture()
    mapping['roles']['bass'].append('bass')
    with pytest.raises(ValueError,match='duplicate subclass'):
        aggregate_role_scores(labels, scores, mapping=mapping)
    mapping = load_role_mapping()
    del mapping['roles']['fx']
    with pytest.raises(ValueError,match='every MUSA role'):
        aggregate_role_scores(labels, scores, mapping=mapping)


def test_export_preserves_native_vectors_failure_and_source_bytes(tmp_path):
    _, labels, scores = fixture()
    native = dict(vocabulary=labels, protocol_sha256='old-protocol', predictions=[
        dict(id='a', scores=scores, error=None, seconds=.1),
        dict(id='b', scores=None, error='decode failed', seconds=.2)])
    source, output = tmp_path/'native.json', tmp_path/'roles.json'
    source.write_text(json.dumps(native))
    before = source.read_bytes()
    export_roles(source, output)
    result = json.loads(output.read_text())
    assert source.read_bytes() == before
    assert result['source_ledger']['sha256'] == hashlib.sha256(before).hexdigest()
    assert result['native_metadata']['vocabulary'] == labels
    for original, augmented in zip(native['predictions'], result['predictions']):
        assert all(augmented[key] == value for key,value in original.items())
    assert result['predictions'][1]['musa_role_aggregation']['role_scores']['bass'] is None
    with pytest.raises(FileExistsError): export_roles(source, output)
    with pytest.raises(FileExistsError): export_roles(source, source)
