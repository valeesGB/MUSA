"""Generated contract acceptance: fixtures are artificial software examples only."""
import hashlib
import json
from pathlib import Path

import pytest

from musa.generated import Inventory, export_inventory, load_inventory, validate_inventory
from musa.retrieval.contracts import configuration_hash

PLAN = Path('benchmarks/generated-v1/attempt-plan.json')
FIXTURE = Path('tests/fixtures/generated-v1/scheduled.json')


def scheduled():
    plan = json.loads(PLAN.read_text())
    receipt = json.loads(PLAN.with_name('freeze.json').read_text())
    return dict(collection_id='fixture', plan_sha256=receipt['plan_sha256'],
                protocol_sha256=receipt['protocol_sha256'], attempts=[
        dict(request=row, events=[dict(id=f'event-{i}', sequence=0,
             kind='scheduled', timestamp='2026-11-09T00:00:00Z')])
        for i, row in enumerate(plan['attempts'])])


def producer():
    return dict(configuration={'generator': 'fixture-only'},
                configuration_sha256=configuration_hash({'generator': 'fixture-only'}),
                runtime={}, sample_manifest_sha256='0'*64, descriptor_manifest_sha256='0'*64)


def event(kind, index, suffix='', **kwargs):
    return dict(id=f'{kind}-{index}{suffix}', sequence=index, kind=kind,
                timestamp=f'2026-11-09T00:00:0{index}Z', **kwargs)


def successful():
    data = scheduled()
    data['attempts'][0]['events'] += [event('running', 1, generator=producer()), event('usable', 2)]
    sid = 'synthetic:fixture:planned-001:0'
    data['audio'] = [dict(sample_id=sid, attempt_id='planned-001', output_index=0,
                          audio_sha256='a'*64, path='audio/one.wav', technical_state='usable',
                          sample_rate=8000, channels=1, frames=800, duration_seconds=0.1)]
    base = dict(sample_id=sid, audio_sha256='a'*64)
    provenance = dict(source='fixture', reference='fixture-code', row=0, transformation='fixture-preprocessing')
    data['measurements'] = [dict(id='measure-1', **base, **{
        name: dict(value=value, provenance=provenance, failure_reason=reason)
        for name, value, reason in [('estimated_bpm', 110., None), ('lfer', .4, None),
                                    ('spectral_centroid_hz', None, 'fixture_failure'), ('rms_mean', 2., None)]})]
    data['predictions'] = [dict(id='predict-1', **base, measurements_id='measure-1', producer=producer(),
        role=dict(scores={r: .1 for r in ('bass','drums','keys','lead')}, score_semantics='cosine',
                  decision=None, status='abstained', reason='experimental'))]
    data['labels'] = [dict(id='label-1', **base, field='role', value=None, source='none',
        state='unresolved', evidence_ids=[], policy='frozen-v1', eligible=False,
        reason='annotation_resources_unavailable')]
    data['dispositions'] = [dict(sample_id=sid, state='uncertain', policy='fixture', reason='unassessed')]
    return data


def independent():
    data = successful()
    base = {k: data['audio'][0][k] for k in ('sample_id', 'audio_sha256')}
    annotation = dict(id='annotation-1', **base, field='role', value='bass', state='known',
        annotator='opaque-rater', method='audio-only', timestamp='2026-11-09T00:00:00Z', resource_addendum='b'*64)
    data['annotations'] = [annotation, dict(annotation, id='annotation-2', value='lead')]
    data['reviews'] = [dict(id='review-1', **base, field='role', value='bass',
        annotation_ids=['annotation-1', 'annotation-2'], reviewer='opaque-reviewer',
        policy='fixture-review', state='resolved', reason='fixture adjudication')]
    data['labels'].append(dict(data['labels'][0], id='label-2', value='bass', source='independent',
        state='independent', evidence_ids=['review-1'], eligible=True, reason=None, supersedes='label-1'))
    return data


@pytest.mark.parametrize('factory', [scheduled, successful, independent])
def test_roundtrip(factory, tmp_path):
    inv = Inventory.model_validate(factory())
    assert Inventory.model_validate_json(inv.model_dump_json()) == inv
    report = export_inventory(inv, tmp_path/'inventory.json', plan_path=PLAN)
    assert report['audio_bytes_verified'] is False
    assert load_inventory(tmp_path/'inventory.json', plan_path=PLAN)[0] == inv
    payload = json.loads((tmp_path/'inventory.json').read_text())
    payload['inventory']['collection_id'] = 'changed'
    (tmp_path/'inventory.json').write_text(json.dumps(payload))
    with pytest.raises(ValueError):
        load_inventory(tmp_path/'inventory.json', plan_path=PLAN)


@pytest.mark.parametrize('terminal', ['generation_failed', 'decode_failed', 'interrupted'])
def test_failures_and_recovery(terminal):
    data = scheduled()
    events = data['attempts'][0]['events']
    events.extend([event('running', 1, generator=producer()), event(terminal, 2, reason='fixture')])
    validate_inventory(Inventory.model_validate(data), PLAN)
    events.append(event('diagnostic_retry', 3, reason='diagnostic only', generator=producer()))
    validate_inventory(Inventory.model_validate(data), PLAN)
    events.append(event('running', 4, generator=producer()))
    with pytest.raises(ValueError):
        Inventory.model_validate(data)
    events.pop()
    if terminal == 'interrupted':
        events.append(event('recovered', 4, generator=producer(), recovery_receipt='idempotency-receipt'))
        events.append(event('generation_failed', 5, reason='recovered outcome'))
        validate_inventory(Inventory.model_validate(data), PLAN)


@pytest.mark.parametrize('state', ['unknown', 'ambiguous', 'multiple', 'out_of_taxonomy', 'disputed'])
def test_uncertain_annotations(state):
    data = independent()
    data['reviews'] = []
    data['labels'] = data['labels'][:1]
    data['annotations'] = [dict(data['annotations'][0], value=None, state=state,
                                roles=['bass', 'lead'] if state == 'multiple' else [])]
    validate_inventory(Inventory.model_validate(data), PLAN)
    data['annotations'][0]['value'] = 'bass'
    with pytest.raises(ValueError):
        Inventory.model_validate(data)


@pytest.mark.parametrize('mutation', [
    lambda d: d['attempts'].pop(),
    lambda d: d['attempts'][0]['request'].update(family_id='wrong'),
    lambda d: d['attempts'][0]['events'].append(d['attempts'][0]['events'][0]),
    lambda d: d['audio'].append(d['audio'][0]),
    lambda d: d['audio'][0].update(path='../escape.wav'),
    lambda d: d['audio'][0].update(path='C:/escape.wav'),
    lambda d: d['audio'][0].update(sample_id='fsld:1'),
    lambda d: d['measurements'][0].update(audio_sha256='b'*64),
    lambda d: d['measurements'][0]['estimated_bpm'].update(value=float('nan')),
    lambda d: d['measurements'][0]['lfer'].update(value=1.1),
    lambda d: d['measurements'][0]['rms_mean'].update(value=True),
    lambda d: d['predictions'][0].update(measurements_id='missing'),
    lambda d: d['predictions'][0]['producer'].update(configuration_sha256='b'*64),
    lambda d: d['labels'][1].update(evidence_ids=['predict-1']),
    lambda d: d['labels'][1].update(evidence_ids=['planned-001']),
    lambda d: d['labels'][1].update(value='piano'),
    lambda d: d['labels'][1].update(supersedes='label-2'),
    lambda d: d['labels'][1].update(supersedes=None),
    lambda d: d['reviews'][0].update(annotation_ids=['predict-1']),
    lambda d: d['reviews'][0].update(value='drums'),
])
def test_reject_invalid(mutation):
    data = independent()
    mutation(data)
    with pytest.raises(ValueError):
        validate_inventory(Inventory.model_validate(data), PLAN)


def test_duplicate_bytes_keep_distinct_identities(tmp_path):
    np = pytest.importorskip('numpy')
    sf = pytest.importorskip('soundfile')
    data = successful()
    (tmp_path/'audio').mkdir()
    path = tmp_path/'audio/one.wav'
    sf.write(path, np.zeros(800), 8000)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    for rows in ('audio', 'measurements', 'predictions', 'labels'):
        for row in data[rows]:
            row['audio_sha256'] = digest
    data['attempts'][1]['events'] += [event('running', 1, '-2', generator=producer()), event('usable', 2, '-2')]
    data['audio'].append(dict(data['audio'][0], sample_id='synthetic:fixture:planned-002:0',
                              attempt_id='planned-002', path='audio/two.wav'))
    (tmp_path/'audio/two.wav').write_bytes(path.read_bytes())
    inv = Inventory.model_validate(data)
    assert validate_inventory(inv, PLAN, tmp_path)['verified_audio_files'] == 2
    path.write_bytes(b'changed')
    with pytest.raises(ValueError, match='audio hash mismatch'):
        validate_inventory(inv, PLAN, tmp_path)


def test_committed_fixtures_and_schema():
    for path in FIXTURE.parent.glob('*.json'):
        load_inventory(path, plan_path=PLAN)
    assert json.loads(Path('schemas/generated-inventory-v1.json').read_text()) == Inventory.model_json_schema()


def test_disputed_review_and_history():
    data = independent()
    data['reviews'][0].update(state='unresolved', value=None, reason='disagreement retained')
    data['labels'][1].update(state='unresolved', value=None, eligible=False, reason='disputed')
    validate_inventory(Inventory.model_validate(data), PLAN)
    assert len(data['annotations']) == 2
    data['labels'][1]['supersedes'] = 'missing'
    with pytest.raises(ValueError):
        Inventory.model_validate(data)


@pytest.mark.parametrize('field,value', [('bpm', 0.), ('bpm', True), ('key', 'H'),
    ('key', 1.), ('lfer', -0.1), ('spectral_centroid_hz', -1.), ('rms_mean', float('inf'))])
def test_field_domains(field, value):
    from musa.generated.inventory_models import FieldValue
    with pytest.raises(ValueError):
        FieldValue(field=field, value=value)


def test_nonempty_fixture_inventory():
    assert len(list(FIXTURE.parent.glob('*.json'))) == 4


def test_decode_dimensions_and_symlink_escape(tmp_path):
    np = pytest.importorskip('numpy')
    sf = pytest.importorskip('soundfile')
    data = successful()
    (tmp_path/'audio').mkdir()
    path = tmp_path/'audio/one.wav'
    sf.write(path, np.zeros(400), 8000)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    for rows in ('audio', 'measurements', 'predictions', 'labels'):
        for row in data[rows]:
            row['audio_sha256'] = digest
    with pytest.raises(ValueError, match='decoded audio mismatch'):
        validate_inventory(Inventory.model_validate(data), PLAN, tmp_path)
    path.unlink()
    path.symlink_to(tmp_path.parent/'outside.wav')
    with pytest.raises(ValueError, match='escapes supplied root'):
        validate_inventory(Inventory.model_validate(data), PLAN, tmp_path)


def test_recovery_keeps_configuration():
    data = scheduled()
    changed = producer()
    changed['configuration'] = {'generator': 'different'}
    changed['configuration_sha256'] = configuration_hash(changed['configuration'])
    data['attempts'][0]['events'] += [event('running', 1, generator=producer()),
        event('interrupted', 2, reason='lost response'),
        event('recovered', 3, generator=changed, recovery_receipt='fixture')]
    with pytest.raises(ValueError, match='recovery cannot change'):
        Inventory.model_validate(data)
