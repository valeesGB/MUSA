"""Portable contract fixtures are built offline; placeholder audio is never decoded."""
import copy
import json
import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from musa.generated import load_bundle, RecordAdapter
from musa.retrieval.contracts.artifacts import file_hash, configuration_hash
from musa.retrieval.contracts.models import Descriptors, Sample

ROOT = Path(__file__).resolve().parents[1]
NOW = '2026-11-09T12:00:00Z'


def write(root, path, data):
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data if isinstance(data, bytes) else json.dumps(data, indent=2).encode())
    return dict(path=path, sha256=file_hash(target))


@pytest.fixture
def bundle(tmp_path):
    root = tmp_path / 'bundle'
    root.mkdir()
    plan = json.loads((ROOT / 'benchmarks/generated-v1/attempt-plan.json').read_text())
    plan_ref = write(root, 'protocol/plan.json', (ROOT / 'benchmarks/generated-v1/attempt-plan.json').read_bytes())
    protocol_ref = write(root, 'protocol/protocol.md', (ROOT / 'docs/evaluation/generated-audio-protocol-v1.md').read_bytes())
    policy = write(root, 'policy.json', {'fixture': 'test policy, not acquired annotations'})
    env = write(root, 'environment.lock', b'test fixture')
    audio = write(root, 'audio/original.wav', b'placeholder bytes: contract/hash fixture only')
    generator = dict(identifier='fixture', revision='fixture-v1', checkpoint_sha256='a'*64,
                     license_reference='fixture-only', environment=env, configuration={},
                     configuration_sha256=configuration_hash({}), device='cpu')
    records = {}
    for index, row in enumerate(plan['attempts']):
        rid = f'request-{index}'
        sid = f"synthetic:fixture:{row['attempt_id']}"
        records[rid] = dict(kind='request', record_id=rid, **row, prompt='fixture prompt')
        records[f'attempt-{index}'] = dict(kind='attempt', record_id=f'attempt-{index}',
            sample_id=sid, attempt_id=row['attempt_id'], request_id=rid,
            family_id=row['family_id'], state='scheduled')
        if index < 5:
            state = ['usable', 'generation_failed', 'decode_failed', 'interrupted_uncertain', 'usable'][index]
            event_ids = [f'event-{index}-0', f'event-{index}-1']
            for seq, status in enumerate(('running', state)):
                records[event_ids[seq]] = dict(kind='event', record_id=event_ids[seq], sample_id=sid,
                    sequence=seq, occurred_at=NOW, state=status,
                    reason='fixture failure' if status not in ('running', 'usable') else None)
            records[f'attempt-{index}'].update(state=state, generator=generator, event_ids=event_ids)
            if state == 'usable':
                aid = f'audio-{index}'
                records[f'attempt-{index}'].update(audio_id=aid, technical_usable=True)
                records[event_ids[-1]]['output'] = audio
                records[aid] = dict(kind='audio', record_id=aid, sample_id=sid, file=audio,
                    sample_rate=8000, channels=1, frames=80000, duration_seconds=10., finite_pcm_verified=True)
    sid = records['attempt-0']['sample_id']
    identity = dict(sample_id=sid, audio_id='audio-0', audio_sha256=audio['sha256'])
    provenance = dict(source='fixture', reference='fixture-method-v1', row=0, transformation='none')
    measurement = lambda value: dict(value=value, provenance=provenance, failure_reason=None if value is not None else 'fixture failure')
    records['descriptors'] = dict(kind='descriptors', record_id='descriptors', **identity,
        producer_reference='fixture-v1', preprocessing={}, estimated_bpm=measurement(80.),
        lfer=measurement(.5), spectral_centroid_hz=measurement(None), rms_mean=measurement(2.))
    records['prediction'] = dict(kind='prediction', record_id='prediction', **identity,
        producer=dict(configuration={}, configuration_sha256=configuration_hash({}), runtime={},
                      sample_manifest_sha256='a'*64, descriptor_manifest_sha256='b'*64),
        role=dict(scores=dict.fromkeys(('bass','drums','keys','lead'), .1), score_semantics='cosine similarity',
                  decision=None, status='abstained', reason='experimental unconditional abstention'), descriptor_id='descriptors')
    for rid, state, roles, value in [('annotation-a', 'known', ['bass'], 'bass'),
                                     ('annotation-b', 'ambiguous', ['bass','lead'], None)]:
        records[rid] = dict(kind='annotation', record_id=rid, **identity, field='role', value=value,
            observer=rid, method='offline fixture', resource_addendum=policy, observed_at=NOW,
            audio_only=True, state=state, roles=roles, raw_observation='fixture original response')
    records['review'] = dict(kind='review', record_id='review', **identity,
        annotation_ids=['annotation-a','annotation-b'], reviewer='fixture', reviewed_at=NOW,
        policy=policy, disposition='accepted', reason='fixture adjudication retaining disagreement')
    records['attempt-0'].update(semantic_disposition='accepted', review_id='review')
    records['label-1'] = dict(kind='label', record_id='label-1', **identity, field='role', value=None,
        source='none', state='unresolved', evidence_ids=[], policy=policy, eligible=False,
        exclusion_reasons=['annotation_resources_unavailable'], version=1)
    records['label-2'] = dict(kind='label', record_id='label-2', **identity, field='role', value='bass',
        source='independent_annotation', state='independent', evidence_ids=['annotation-a','review'],
        policy=policy, eligible=True, exclusion_reasons=[], version=2, supersedes='label-1')
    for index in (0, 4):
        for field in ('role', 'bpm', 'key', 'instrument', 'lfer', 'spectral_centroid_hz', 'rms_mean'):
            if index == 0 and field == 'role':
                continue
            rid = f'unresolved-{index}-{field}'
            records[rid] = dict(kind='label', record_id=rid,
                sample_id=records[f'attempt-{index}']['sample_id'], audio_id=f'audio-{index}',
                audio_sha256=audio['sha256'], field=field, value=None, source='none',
                state='unresolved', evidence_ids=[], policy=policy, eligible=False,
                exclusion_reasons=['annotation_resources_unavailable'], version=1)
    manifest = dict(collection_id='fixture', release_version='fixture-v1', plan=plan_ref,
                    protocol=protocol_ref, records={})
    return root, manifest, records


def save_bundle(bundle):
    root, manifest, records = bundle
    manifest = copy.deepcopy(manifest)
    manifest['records'] = {rid: write(root, f'records/{rid}.json', record) for rid, record in records.items()}
    write(root, 'manifest.json', manifest)
    return root / 'manifest.json'


def test_roundtrip_and_portability(bundle, tmp_path):
    path = save_bundle(bundle)
    manifest, records = load_bundle(path)
    for record in records.values():
        assert RecordAdapter.validate_json(record.model_dump_json()) == record
    destination = tmp_path / 'copied'
    shutil.copytree(path.parent, destination)
    assert load_bundle(destination / 'manifest.json') == (manifest, records)
    assert records['prediction'].role.decision is None
    assert records['descriptors'].spectral_centroid_hz.value is None
    # Distinct attempts with identical bytes keep distinct identities.
    assert records['audio-0'].file.sha256 == records['audio-4'].file.sha256
    assert records['audio-0'].sample_id != records['audio-4'].sample_id


@pytest.mark.parametrize('mutation', [
    lambda r: r['attempt-1'].update(sample_id=r['attempt-0']['sample_id']),
    lambda r: r['prediction'].update(audio_sha256='f'*64),
    lambda r: r['prediction'].update(descriptor_id='missing'),
    lambda r: r['attempt-0'].update(generator=None),
    lambda r: r['attempt-0']['generator'].update(configuration_sha256='f'*64),
    lambda r: r['attempt-0'].update(sample_id='fsld:123'),
    lambda r: r['descriptors']['lfer'].update(value=1.1),
    lambda r: r['descriptors']['estimated_bpm'].update(value=0.),
    lambda r: r['audio-0']['file'].update(path='../escape.wav'),
    lambda r: r['audio-0']['file'].update(path='/absolute.wav'),
    lambda r: r['audio-0']['file'].update(path='C:\\audio.wav'),
    lambda r: r['label-2'].update(supersedes='missing'),
    lambda r: r['label-2'].update(evidence_ids=['prediction']),
    lambda r: r['label-2'].update(value='lead'),
    lambda r: r['annotation-a'].update(value='piano'),
    lambda r: r['request-0'].update(requested_bpm=140.),
    lambda r: r.pop('attempt-47'),
    lambda r: r['event-0-1'].update(state='running'),
    lambda r: r['label-2'].update(eligible=True, exclusion_reasons=['rejected']),
    lambda r: r['label-1'].update(value='bass'),
    lambda r: r['prediction']['role'].update(decision='bass'),
])
def test_invalid_bundles(bundle, mutation):
    mutation(bundle[2])
    with pytest.raises((ValueError, ValidationError)):
        load_bundle(save_bundle(bundle))


def test_checksums_and_reference_identity(bundle):
    path = save_bundle(bundle)
    (path.parent / 'records/request-0.json').write_text('{}')
    with pytest.raises(ValueError, match='hash mismatch'):
        load_bundle(path)
    path = save_bundle(bundle)
    bundle[2]['request-0']['record_id'] = 'wrong'
    with pytest.raises(ValueError, match='identity mismatch'):
        load_bundle(save_bundle(bundle))


def test_derived_and_diagnostic(bundle):
    root, _, records = bundle
    derived = copy.deepcopy(records['audio-0'])
    derived.update(record_id='derived', parent_id='audio-0', transformation='fixture conversion',
                   configuration={'format': 'wav'})
    derived['file'] = write(root, 'audio/derived.wav', b'fixture derived bytes')
    records['derived'] = derived
    event = copy.deepcopy(records['event-1-1'])
    event.update(record_id='diagnostic', sequence=2, diagnostic_retry_of='event-1-1')
    records['diagnostic'] = event
    records['attempt-1']['event_ids'].append('diagnostic')
    load_bundle(save_bundle(bundle))
    derived['parent_id'] = 'derived'
    with pytest.raises(ValueError, match='cycle'):
        load_bundle(save_bundle(bundle))


def test_uncertain_rejected_and_multiple(bundle):
    records = bundle[2]
    records['annotation-b'].update(state='multiple')
    records.pop('label-2')
    records['review']['disposition'] = 'rejected'
    records['attempt-0']['semantic_disposition'] = 'rejected'
    _, loaded = load_bundle(save_bundle(bundle))
    assert loaded['attempt-0'].technical_usable
    assert loaded['label-1'].value is None
    records['review']['disposition'] = 'uncertain'
    records['attempt-0']['semantic_disposition'] = 'uncertain'
    load_bundle(save_bundle(bundle))


def test_existing_fsld_envelopes_reject_synthetic(bundle):
    identity = dict(sample_id='synthetic:fixture:planned-001', audio_sha256='a'*64)
    with pytest.raises(ValidationError):
        Sample.model_validate(dict(**identity, source_sound_id=1, memberships=[]))
    descriptor = bundle[2]['descriptors']
    descriptor = {k: v for k, v in descriptor.items() if k in Descriptors.model_fields}
    with pytest.raises(ValidationError):
        Descriptors.model_validate(descriptor)


def test_symlink_escape(bundle, tmp_path):
    path = save_bundle(bundle)
    original = path.parent / 'audio/original.wav'
    outside = tmp_path / 'outside.wav'
    original.replace(outside)
    original.symlink_to(outside)
    with pytest.raises(ValueError, match='escapes'):
        load_bundle(path)


def test_missing_field_and_duplicate_json(bundle):
    bundle[2].pop('unresolved-0-key')
    with pytest.raises(ValueError, match='per-field'):
        load_bundle(save_bundle(bundle))
    path = save_bundle(bundle)
    path.write_text('{"collection_id":"one","collection_id":"two"}')
    with pytest.raises(ValueError, match='duplicate JSON key'):
        load_bundle(path)


def test_validator_cli(bundle):
    import subprocess
    result = subprocess.run(['uv', 'run', 'python', 'scripts/validate_generated_contracts.py',
                             str(save_bundle(bundle))], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['valid'] is True


@pytest.mark.parametrize('state', ['unknown', 'out_of_taxonomy'])
def test_unknown_annotations(bundle, state):
    records = bundle[2]
    records['annotation-b'].update(state=state, roles=[])
    load_bundle(save_bundle(bundle))


def test_prediction_failure_and_unresolved(bundle):
    records = bundle[2]
    records['prediction']['role'].update(status='failed', scores=dict.fromkeys(
        ('bass', 'drums', 'keys', 'lead')), reason='fixture inference failure')
    records.pop('label-2')
    load_bundle(save_bundle(bundle))


def test_history_branches_and_terminal_replay(bundle):
    records = bundle[2]
    records['branch'] = dict(records['label-2'], record_id='branch')
    with pytest.raises(ValueError, match='duplicate field label'):
        load_bundle(save_bundle(bundle))
    records.pop('branch')
    records['replay'] = dict(records['event-1-0'], record_id='replay', sequence=2)
    records['attempt-1']['event_ids'].append('replay')
    with pytest.raises(ValueError, match='terminal'):
        load_bundle(save_bundle(bundle))
