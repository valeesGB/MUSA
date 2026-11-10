"""Generated original analysis and append-only field decisions; no FSLD joins."""
import io
import json
from pathlib import Path

import librosa
import soundfile as sf

from musa.retrieval import acoustics
from musa.retrieval.clap import read_audio, prepare_waveform
from musa.retrieval.contracts import configuration_hash, file_hash
from musa.retrieval.contracts.models import Provenance
from musa.screening.models import Producer, RolePrediction
from musa.screening.roles import RoleScorer, failed
from .artifacts import load_bundle
from .models import Audio, Annotation, Review, FieldLabel, GeneratedDescriptors, GeneratedPrediction, RecordAdapter
from .runner import writer, commit, object_file, durable, FIELDS

POLICY = Path(__file__).with_name('label-policy-v1.json')


def put(records, record):
    previous = records.get(record.record_id)
    if previous is not None and previous != record:
        raise ValueError('immutable record ID collision')
    records[record.record_id] = record
    return record


def identified(cls, prefix, **values):
    record = cls(record_id='pending', **values)
    payload = record.model_dump(mode='json', exclude={'record_id'})
    return record.model_copy(update={'record_id': prefix + '-' + configuration_hash(payload)})


def latest(records, audio, field):
    return max((r for r in records.values() if isinstance(r, FieldLabel)
                and r.audio_id == audio.record_id and r.field == field), key=lambda r: r.version)


def label(records, audio, field, policy, *, value=None, source='none', state='unresolved', evidence_ids=(), reasons=('independent_evidence_unavailable',)):
    previous = latest(records, audio, field)
    values = dict(sample_id=audio.sample_id, audio_id=audio.record_id, audio_sha256=audio.file.sha256,
                  field=field, value=value, source=source, state=state, evidence_ids=list(evidence_ids),
                  policy=policy, eligible=state == 'independent', exclusion_reasons=list(reasons))
    if all(getattr(previous, key) == val for key, val in values.items()):
        return
    put(records, identified(FieldLabel, 'label', **values, version=previous.version + 1, supersedes=previous.record_id))


def cached(path, key, compute, validate):
    try:
        payload = json.loads(path.read_bytes())
        if payload['key'] != key or payload['sha256'] != configuration_hash(payload['value']):
            raise ValueError('cache checksum mismatch')
        validate(payload['value'])
        return payload['value'], True
    except (OSError, ValueError, KeyError, TypeError):
        value = compute()
        validate(value)
        # Failed results are retained as evidence but retried on the next processing run.
        if (value.get('status') == 'abstained' or
                ('status' not in value and all(v['value'] is not None for v in value.values()))):
            durable(path, json.dumps(dict(key=key, value=value, sha256=configuration_hash(value)), allow_nan=False).encode())
        return value, False


def process(root, cache, encoder, *, hook=lambda stage: None):
    root, cache = Path(root), Path(cache)
    with writer(root):
        manifest, records = load_bundle(root / 'manifest.json')
        scorer = RoleScorer(encoder)
        config = acoustics.configuration()
        runtime = encoder.metadata()
        complete = dict(acoustics=config, role=scorer.configuration, runtime=runtime,
                        implementation=file_hash(Path(__file__)), policy=file_hash(POLICY))
        fingerprint = configuration_hash(complete)
        producer_ref = object_file(root, json.dumps(complete, sort_keys=True).encode(), '.json')
        policy = object_file(root, POLICY.read_bytes(), '.json')
        stats = dict(originals=0, descriptor_hits=0, role_hits=0, descriptor_failures=0, role_failures=0)
        for audio in list(records.values()):
            if not isinstance(audio, Audio) or audio.parent_id is not None:
                continue
            stats['originals'] += 1
            path = audio.file.verify(root)
            # Decode and hash the same snapshot even on cache hits.
            wave, rate, _ = read_audio(path, audio.file.sha256)
            base = cache / fingerprint / audio.file.sha256
            key = dict(audio_sha256=audio.file.sha256, configuration=fingerprint)
            def measurements():
                try:
                    snapshot = path.read_bytes()
                    import hashlib
                    if hashlib.sha256(snapshot).hexdigest() != audio.file.sha256:
                        raise ValueError('source hash changed during extraction')
                    raw, original_rate = sf.read(io.BytesIO(snapshot), dtype='float64', always_2d=True)
                    mono = raw.mean(axis=1)
                    if original_rate != config['resample']['sr']:
                        mono = librosa.resample(mono, orig_sr=original_rate, target_sr=config['resample']['sr'], res_type='soxr_hq', fix=True, scale=False)
                    return acoustics.measure(mono, config)
                except Exception as exc:
                    return {f: acoustics.failure(f'{type(exc).__name__}: {exc}') for f in acoustics.FIELDS}
            def validate_measurements(values):
                provenance = Provenance(source='musa-acoustics-v1', reference=producer_ref.path, row=0,
                                        transformation='complete-loop CPU extraction; see configuration')
                return {f: dict(**values[f], provenance=provenance) for f in acoustics.FIELDS}
            def validate_values(values):
                GeneratedDescriptors(record_id='validation', sample_id=audio.sample_id,
                    audio_id=audio.record_id, audio_sha256=audio.file.sha256,
                    producer_reference=producer_ref.path, preprocessing=complete,
                    **validate_measurements(values))
            values, hit = cached(base.with_suffix('.descriptors.json'), key, measurements, validate_values)
            stats['descriptor_hits'] += hit
            stats['descriptor_failures'] += sum(v['value'] is None for v in values.values())
            descriptor = put(records, identified(GeneratedDescriptors, 'descriptors',
                sample_id=audio.sample_id, audio_id=audio.record_id, audio_sha256=audio.file.sha256,
                producer_reference=producer_ref.path, preprocessing=complete, **validate_measurements(values)))
            def score():
                try:
                    return scorer.score(prepare_waveform(wave, rate)).model_dump(mode='json')
                except Exception as exc:
                    return failed(f'{type(exc).__name__}: {exc}').model_dump(mode='json')
            def validate_role(value):
                role = RolePrediction.model_validate(value)
                if role.status not in ('abstained', 'failed') or role.decision is not None or role.reference_domain_validation_receipt is not None or role.generated_domain_validation_receipt is not None:
                    raise ValueError('incompatible experimental role policy')
            role, hit = cached(base.with_suffix('.role.json'), key, score, validate_role)
            stats['role_hits'] += hit
            stats['role_failures'] += role['status'] == 'failed'
            producer = Producer(configuration=complete, configuration_sha256=fingerprint, runtime=runtime,
                sample_manifest_sha256=configuration_hash(audio.model_dump(mode='json')),
                descriptor_manifest_sha256=configuration_hash(descriptor.model_dump(mode='json')))
            prediction = put(records, identified(GeneratedPrediction, 'prediction',
                sample_id=audio.sample_id, audio_id=audio.record_id, audio_sha256=audio.file.sha256,
                descriptor_id=descriptor.record_id, producer=producer, role=RolePrediction.model_validate(role)))
            for field in FIELDS:
                if latest(records, audio, field).state == 'independent':
                    continue
                name = 'estimated_bpm' if field == 'bpm' else field
                if name in acoustics.FIELDS:
                    measurement = getattr(descriptor, name)
                    if measurement.value is not None:
                        label(records, audio, field, policy, value=measurement.value, source='measurement',
                              state='measurement', evidence_ids=[descriptor.record_id], reasons=['measurement_not_independent_annotation'])
                    else:
                        label(records, audio, field, policy, source='measurement', state='failed',
                              evidence_ids=[descriptor.record_id], reasons=[measurement.failure_reason])
                else:
                    reason = {'role': role['status'], 'key': 'unsupported_key', 'instrument': 'instrument_evidence_unavailable'}[field]
                    label(records, audio, field, policy, reasons=[reason])
            hook('before_commit')
            manifest = commit(root, manifest, records)
            hook('committed')
        return stats


def import_reviews(root, incoming):
    """Import portable annotation/review records; resources must already be in bundle."""
    root = Path(root)
    with writer(root):
        manifest, records = load_bundle(root / 'manifest.json')
        policy = object_file(root, POLICY.read_bytes(), '.json')
        incoming = [RecordAdapter.validate_json(json.dumps(row)) for row in incoming]
        if any(not isinstance(r, (Annotation, Review)) for r in incoming):
            raise ValueError('only annotations and reviews may be imported')
        new_reviews = {r.record_id for r in incoming if isinstance(r, Review) and r.record_id not in records}
        for record in incoming:
            put(records, record)
        # Validate resources and joins before using any imported evidence.
        from .artifacts import validate_records
        validate_records(manifest, records, json.loads(manifest.plan.verify(root).read_bytes()), root)
        for review in incoming:
            if not isinstance(review, Review) or review.record_id not in new_reviews:
                continue
            audio = records[review.audio_id]
            observations = [records[rid] for rid in review.annotation_ids]
            for field in sorted({o.field for o in observations}):
                selected = [o for o in observations if o.field == field]
                known = [o for o in selected if o.state == 'known']
                if review.disposition == 'accepted' and len(known) == len(selected) and len({str(o.value) for o in known}) == 1:
                    label(records, audio, field, policy, value=known[0].value, source='independent_annotation',
                          state='independent', evidence_ids=[o.record_id for o in selected] + [review.record_id], reasons=[])
                else:
                    label(records, audio, field, policy, source='independent_annotation',
                          evidence_ids=[o.record_id for o in selected] + [review.record_id], reasons=['review_rejected_or_unresolved_disagreement'])
        commit(root, manifest, records)
