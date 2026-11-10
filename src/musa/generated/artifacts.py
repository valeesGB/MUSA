"""Checksummed portable JSON bundle loading and relational validation."""
import json
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from musa.retrieval.contracts.models import Contract, Nonblank
from musa.retrieval.contracts.artifacts import FileReference
from .models import (
    Token, RecordAdapter, Request, Event, Attempt, Audio, AudioRecord,
    GeneratedDescriptors, GeneratedPrediction, Annotation, Review, FieldLabel,
)

# TASK-028's immutable v1 receipt. A new protocol requires a new contract version.
PLAN_SHA256 = '9bdf11f03a6161dd811e172d73098f3cbe537d970370235606b7e439b72cf81d'
PROTOCOL_SHA256 = '65eae1563ca032e9ab051d6a581f69c53819c7a48c17a8a362d1c3dc8e1442ed'


EXPANSION_PLAN_SHA256 = '74bdc2946b7f0e9894715816b186df24fbeea4fdbc8e4da152fc8b61ee60f8ce'


class Manifest(Contract):
    schema_version: Literal['musa-generated-bundle-1.0.0'] = 'musa-generated-bundle-1.0.0'
    collection_id: Token
    release_version: Nonblank
    plan: FileReference
    protocol: FileReference
    records: dict[Token, FileReference] = Field(min_length=1)

    @model_validator(mode='after')
    def frozen(self):
        if self.plan.sha256 not in (PLAN_SHA256, EXPANSION_PLAN_SHA256) or self.protocol.sha256 != PROTOCOL_SHA256:
            raise ValueError('collection must bind frozen v1 plan and protocol')
        paths = [r.path for r in self.records.values()]
        if len(paths) != len(set(paths)):
            raise ValueError('record paths must be unique')
        return self


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def _read_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_unique_object)


def load_bundle(manifest_path: Path):
    """Validate exact record inventory, file bytes and graph; perform no acquisition."""
    manifest = Manifest.model_validate_json(json.dumps(_read_json(manifest_path)))
    root = manifest_path.parent
    plan = _read_json(manifest.plan.verify(root))
    manifest.protocol.verify(root)
    records = {}
    for rid, ref in manifest.records.items():
        record = RecordAdapter.validate_json(json.dumps(_read_json(ref.verify(root))))
        if rid != record.record_id:
            raise ValueError('record reference/identity mismatch')
        records[rid] = record
    validate_records(manifest, records, plan, root)
    return manifest, records


def validate_records(manifest, records, plan, root):
    def typed(rid, cls):
        record = records.get(rid)
        if not isinstance(record, cls):
            raise ValueError(f'missing or wrong-kind reference: {rid}')
        return record

    def same_audio(left, right):
        if (left.sample_id, left.audio_id, left.audio_sha256) != (right.sample_id, right.audio_id, right.audio_sha256):
            raise ValueError('evidence audio identity mismatch')

    requests = [r for r in records.values() if isinstance(r, Request)]
    attempts = [r for r in records.values() if isinstance(r, Attempt)]
    planned = {p['attempt_id']: p for p in plan['attempts']}
    if len(attempts) != len(planned) or {a.attempt_id for a in attempts} != set(planned):
        raise ValueError('all planned attempts required, exactly once')
    if len(requests) != len(planned) or {r.attempt_id for r in requests} != set(planned):
        raise ValueError('exact request inventory required')
    samples = {a.sample_id: a for a in attempts}
    if len(samples) != len(attempts):
        raise ValueError('duplicate sample identity')
    event_owners = []
    originals = []
    for attempt in attempts:
        if attempt.sample_id != f'synthetic:{manifest.collection_id}:{attempt.attempt_id}':
            raise ValueError('collection/attempt sample identity mismatch')
        request = typed(attempt.request_id, Request)
        expected = planned[attempt.attempt_id]
        if any(getattr(request, key) != value for key, value in expected.items()):
            raise ValueError('request differs from frozen plan')
        if attempt.family_id != request.family_id:
            raise ValueError('family mismatch')
        if request.requested_key is not None:
            raise ValueError('v1 has no requested key')
        if attempt.event_ids and attempt.generator is None:
            raise ValueError('events require generator provenance')
        if attempt.generator:
            attempt.generator.environment.verify(root)
            if not request.prompt:
                raise ValueError('execution requires exact prompt')
        events = [typed(rid, Event) for rid in attempt.event_ids]
        event_owners.extend(attempt.event_ids)
        if any(e.sample_id != attempt.sample_id for e in events):
            raise ValueError('event sample mismatch')
        if [e.sequence for e in events] != list(range(len(events))):
            raise ValueError('event sequence must be contiguous')
        if any(a.occurred_at > b.occurred_at for a, b in zip(events, events[1:])):
            raise ValueError('event times out of order')
        primary = [e for e in events if e.diagnostic_retry_of is None]
        transitions = {'scheduled': {'running'}, 'running': {'usable', 'generation_failed', 'decode_failed', 'interrupted_uncertain'}}
        state = 'scheduled'
        for event in primary:
            if event.state not in transitions.get(state, set()):
                raise ValueError('illegal primary transition or replay of terminal outcome')
            state = event.state
        if state != attempt.state:
            raise ValueError('attempt/event outcome mismatch')
        for event in events:
            if event.output:
                event.output.verify(root)
            if event.diagnostic_retry_of:
                parent = typed(event.diagnostic_retry_of, Event)
                if parent not in events[:event.sequence] or parent.sample_id != event.sample_id:
                    raise ValueError('diagnostic retry needs prior event in same attempt')
        if attempt.audio_id:
            audio = typed(attempt.audio_id, Audio)
            if audio.sample_id != attempt.sample_id or audio.parent_id is not None:
                raise ValueError('attempt must reference its immutable original audio')
            if not primary or primary[-1].output != audio.file:
                raise ValueError('usable event must bind exact immutable audio output')
            originals.append(audio.record_id)
        if attempt.review_id:
            review = typed(attempt.review_id, Review)
            if review.sample_id != attempt.sample_id or review.audio_id != attempt.audio_id or review.disposition != attempt.semantic_disposition:
                raise ValueError('semantic review mismatch')
    if len(event_owners) != len(set(event_owners)) or set(event_owners) != {r.record_id for r in records.values() if isinstance(r, Event)}:
        raise ValueError('event inventory mismatch')
    for record in records.values():
        if isinstance(record, Audio):
            typed(samples.get(record.sample_id).record_id if record.sample_id in samples else '', Attempt)
            record.file.verify(root)
            if record.parent_id is None:
                if record.record_id not in originals:
                    raise ValueError('unowned immutable audio')
            else:
                visited = {record.record_id}
                current = record
                while current.parent_id:
                    current = typed(current.parent_id, Audio)
                    if current.sample_id != record.sample_id or current.record_id in visited:
                        raise ValueError('invalid derived parent or cycle')
                    visited.add(current.record_id)
        if isinstance(record, AudioRecord):
            audio = typed(record.audio_id, Audio)
            if (record.sample_id, record.audio_sha256) != (audio.sample_id, audio.file.sha256):
                raise ValueError('audio-hash join mismatch')
        if isinstance(record, GeneratedPrediction):
            same_audio(record, typed(record.descriptor_id, GeneratedDescriptors))
        if isinstance(record, Annotation):
            record.resource_addendum.verify(root)
        if isinstance(record, Review):
            record.policy.verify(root)
            if len(set(record.annotation_ids)) != len(record.annotation_ids):
                raise ValueError('duplicate review evidence')
            for rid in record.annotation_ids:
                same_audio(record, typed(rid, Annotation))
        if isinstance(record, FieldLabel):
            record.policy.verify(root)
            evidence = [typed(rid, (GeneratedDescriptors, GeneratedPrediction, Annotation, Review)) for rid in record.evidence_ids]
            for item in evidence:
                same_audio(record, item)
            if record.source == 'none' and (record.state != 'unresolved' or record.evidence_ids):
                raise ValueError('no source requires unresolved empty evidence')
            if record.state == 'independent':
                observations = [e for e in evidence if isinstance(e, Annotation) and e.field == record.field and e.state == 'known' and e.value == record.value]
                reviews = [e for e in evidence if isinstance(e, Review) and e.disposition == 'accepted']
                if not observations or not any(o.record_id in r.annotation_ids for o in observations for r in reviews):
                    raise ValueError('independent label requires matching annotation and accepted review')
            if record.source == 'experimental_prediction':
                predictions = [e for e in evidence if isinstance(e, GeneratedPrediction)]
                if record.field != 'role' or not predictions or any(p.role.decision != record.value for p in predictions):
                    raise ValueError('prediction label requires actual matching role decision')
            if record.source == 'measurement':
                name = 'estimated_bpm' if record.field == 'bpm' else record.field
                measurements = [getattr(e, name, None) for e in evidence if isinstance(e, GeneratedDescriptors)]
                if not measurements or not any(m is not None and m.value == record.value for m in measurements):
                    raise ValueError('measurement label requires matching measurement')
            if record.supersedes:
                previous = typed(record.supersedes, FieldLabel)
                same_audio(record, previous)
                if previous.field != record.field or previous.version + 1 != record.version:
                    raise ValueError('invalid label history')
    labels = [r for r in records.values() if isinstance(r, FieldLabel)]
    keys = [(r.audio_id, r.field, r.version) for r in labels]
    if len(keys) != len(set(keys)):
        raise ValueError('duplicate field label version or branched history')
    for audio_id in originals:
        fields = {r.field for r in labels if r.audio_id == audio_id}
        if fields != {'role', 'bpm', 'key', 'instrument', 'lfer', 'spectral_centroid_hz', 'rms_mean'}:
            raise ValueError('each usable original requires explicit per-field labels, including unresolved')
