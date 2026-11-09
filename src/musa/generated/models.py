"""Versioned offline generated-data contracts, independent of FSLD ingestion."""
from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field, TypeAdapter, model_validator
from musa.retrieval.contracts.models import (
    Contract, Count, Descriptors, Key, Nonblank, Nonnegative, Number, Positive,
    RelativePath, Role, Sha256,
)
from musa.screening.models import KeyEstimate, NativeDiagnostics, Producer, RolePrediction

Token = Annotated[str, Field(pattern=r'^[a-zA-Z0-9_-]+$')]
SyntheticID = Annotated[str, Field(pattern=r'^synthetic:[a-zA-Z0-9_-]+:[a-zA-Z0-9_-]+:(0|[1-9][0-9]*)$')]
LabelField = Literal['role', 'bpm', 'key', 'lfer', 'spectral_centroid_hz', 'rms_mean']


class Request(Contract):
    attempt_id: Token
    family_id: Nonblank
    requested_role: Role
    requested_bpm: Positive
    timbre_condition: Literal['A', 'B']
    requested_timbre: Nonblank
    seed: Count
    requested_duration_seconds: Positive
    prompt: Nonblank | None = None


class Event(Contract):
    id: Nonblank
    sequence: Count
    kind: Literal['scheduled', 'running', 'usable', 'generation_failed', 'decode_failed',
                  'interrupted', 'recovered', 'diagnostic_retry']
    timestamp: Annotated[str, Field(pattern=r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$')]
    reason: Nonblank | None = None
    recovery_receipt: Nonblank | None = None
    generator: Producer | None = None

    @model_validator(mode='after')
    def details(self):
        datetime.fromisoformat(self.timestamp.replace('Z', '+00:00'))
        if self.kind in ('generation_failed', 'decode_failed', 'interrupted', 'diagnostic_retry') and not self.reason:
            raise ValueError('failure/interruption/diagnostic reason required')
        if self.kind == 'recovered' and not self.recovery_receipt:
            raise ValueError('idempotent recovery receipt required')
        if self.kind in ('running', 'recovered', 'diagnostic_retry') and self.generator is None:
            raise ValueError('execution requires generator provenance')
        return self


class Attempt(Contract):
    request: Request
    events: list[Event] = Field(min_length=1)

    @model_validator(mode='after')
    def transitions(self):
        state = None
        execution_configuration = None
        allowed = {None: {'scheduled'}, 'scheduled': {'running'},
                   'running': {'usable', 'generation_failed', 'decode_failed', 'interrupted'},
                   'interrupted': {'recovered'}, 'recovered': {'usable', 'generation_failed', 'decode_failed', 'interrupted'}}
        for i, event in enumerate(self.events):
            if event.sequence != i:
                raise ValueError('events must have contiguous ordered sequence')
            if i and datetime.fromisoformat(event.timestamp) < datetime.fromisoformat(self.events[i-1].timestamp):
                raise ValueError('events must have ordered timestamps')
            if event.kind == 'diagnostic_retry':
                if state not in ('usable', 'generation_failed', 'decode_failed', 'interrupted'):
                    raise ValueError('diagnostic retry requires preserved outcome')
                continue
            if event.kind in ('running', 'recovered'):
                config = event.generator.configuration_sha256
                if execution_configuration is not None and config != execution_configuration:
                    raise ValueError('recovery cannot change generator configuration')
                execution_configuration = config
            if event.kind not in allowed.get(state, set()):
                raise ValueError('invalid attempt transition or terminal replacement')
            state = event.kind
        return self

    @property
    def state(self):
        return next(e.kind for e in reversed(self.events) if e.kind != 'diagnostic_retry')


class Audio(Contract):
    sample_id: SyntheticID
    attempt_id: Token
    output_index: Count
    audio_sha256: Sha256
    path: RelativePath
    technical_state: Literal['usable', 'decode_failed', 'unverified']
    sample_rate: Annotated[int, Field(gt=0)] | None = None
    channels: Annotated[int, Field(gt=0)] | None = None
    frames: Annotated[int, Field(gt=0)] | None = None
    duration_seconds: Positive | None = None
    failure_reason: Nonblank | None = None
    parent_id: SyntheticID | None = None
    conversion: Producer | None = None

    @model_validator(mode='after')
    def technical(self):
        if self.technical_state == 'usable':
            if any(getattr(self, f) is None for f in ('sample_rate', 'channels', 'frames', 'duration_seconds')):
                raise ValueError('usable audio requires decoded dimensions')
            if abs(self.duration_seconds - self.frames/self.sample_rate) > 1e-6:
                raise ValueError('duration differs from decoded frames')
            if self.failure_reason is not None:
                raise ValueError('usable audio cannot have decode failure')
        elif self.failure_reason is None:
            raise ValueError('unusable/unverified audio requires reason')
        if (self.parent_id is None) != (self.conversion is None):
            raise ValueError('derivative requires parent and conversion provenance')
        return self


class Measurements(Descriptors):
    """Reuse every descriptor component and domain, replacing only source identity."""
    sample_id: SyntheticID
    id: Nonblank


class GeneratedPrediction(Contract):
    id: Nonblank
    sample_id: SyntheticID
    audio_sha256: Sha256
    producer: Producer
    measurements_id: Nonblank
    role: RolePrediction
    key_estimate: KeyEstimate = Field(default_factory=KeyEstimate)
    native_diagnostics: NativeDiagnostics = Field(default_factory=NativeDiagnostics)


class FieldValue(Contract):
    field: LabelField
    value: Number | str | None

    @model_validator(mode='after')
    def domain(self):
        if self.value is not None:
            domain = {'role': Role, 'key': Key, 'bpm': Positive,
                      'lfer': Annotated[Number, Field(ge=0, le=1)],
                      'spectral_centroid_hz': Nonnegative, 'rms_mean': Nonnegative}[self.field]
            self.value = TypeAdapter(domain).validate_python(self.value)
        return self


class Evidence(FieldValue):
    id: Nonblank
    sample_id: SyntheticID
    audio_sha256: Sha256


class Annotation(Evidence):
    source: Literal['independent_audio'] = 'independent_audio'
    state: Literal['known', 'unknown', 'ambiguous', 'multiple', 'out_of_taxonomy', 'disputed']
    roles: list[Role] = Field(default_factory=list)
    role_presence: dict[Role, bool | None] = Field(default_factory=dict)
    annotator: Nonblank
    method: Nonblank
    timestamp: Nonblank
    resource_addendum: Sha256
    blinded: Literal[True] = True
    notes: Nonblank | None = None

    @model_validator(mode='after')
    def observation(self):
        if (self.value is not None) != (self.state == 'known'):
            raise ValueError('only known observation has scalar value')
        if self.state == 'multiple' and (self.field != 'role' or len(set(self.roles)) < 2):
            raise ValueError('multiple observation requires multiple explicit roles')
        if any(self.role_presence.get(role) is False for role in self.roles):
            raise ValueError('multiple roles contradict explicit absence')
        if len(set(self.roles)) != len(self.roles):
            raise ValueError('duplicate roles')
        if self.field != 'role' and (self.roles or self.role_presence):
            raise ValueError('role diagnostics only apply to role')
        if self.state != 'multiple' and self.roles:
            raise ValueError('roles list reserved for multiple observations')
        if self.field == 'role' and self.value is not None and self.role_presence.get(self.value) is False:
            raise ValueError('role contradicts explicit absence')
        return self


class Review(Evidence):
    annotation_ids: list[Nonblank] = Field(min_length=1)
    reviewer: Nonblank
    policy: Nonblank
    state: Literal['resolved', 'unresolved']
    reason: Nonblank
    supersedes: Nonblank | None = None

    @model_validator(mode='after')
    def resolution(self):
        if (self.value is not None) != (self.state == 'resolved'):
            raise ValueError('resolved review requires value; unresolved requires null')
        return self


class Label(Evidence):
    source: Literal['measurement', 'prediction', 'independent', 'none']
    state: Literal['measurement', 'provisional', 'silver', 'independent', 'unresolved', 'failed']
    evidence_ids: list[Nonblank]
    policy: Nonblank
    eligible: bool
    reason: Nonblank | None = None
    supersedes: Nonblank | None = None

    @model_validator(mode='after')
    def support(self):
        if self.state in ('unresolved', 'failed'):
            if self.value is not None or self.eligible or self.reason is None:
                raise ValueError('unresolved/failed labels require null, exclusion and reason')
        elif self.value is None or not self.evidence_ids:
            raise ValueError('non-null label requires evidence')
        if self.source == 'none' and self.state not in ('unresolved', 'failed'):
            raise ValueError('missing source cannot support label')
        expected = {'measurement': 'measurement', 'provisional': 'prediction',
                    'silver': 'prediction', 'independent': 'independent'}
        if self.state in expected and self.source != expected[self.state]:
            raise ValueError('label state/source mismatch')
        if self.eligible and self.state in ('provisional', 'silver'):
            raise ValueError('experimental predictions are not independent evaluation labels')
        return self


class Disposition(Contract):
    sample_id: SyntheticID
    state: Literal['accepted', 'uncertain', 'rejected']
    policy: Nonblank
    reason: Nonblank


class Inventory(Contract):
    schema_version: Literal['musa-generated-inventory-1.0.0'] = 'musa-generated-inventory-1.0.0'
    collection_id: Token
    plan_sha256: Sha256
    protocol_sha256: Sha256
    attempts: list[Attempt]
    audio: list[Audio] = Field(default_factory=list)
    measurements: list[Measurements] = Field(default_factory=list)
    predictions: list[GeneratedPrediction] = Field(default_factory=list)
    annotations: list[Annotation] = Field(default_factory=list)
    reviews: list[Review] = Field(default_factory=list)
    labels: list[Label] = Field(default_factory=list)
    dispositions: list[Disposition] = Field(default_factory=list)

    @model_validator(mode='after')
    def joins(self):
        def unique(rows, key):
            result = {getattr(r, key): r for r in rows}
            if len(result) != len(rows):
                raise ValueError(f'duplicate {key}')
            return result
        attempts = unique([a.request for a in self.attempts], 'attempt_id')
        outcomes = {a.request.attempt_id: a.state for a in self.attempts}
        unique([e for a in self.attempts for e in a.events], 'id')
        assets = unique(self.audio, 'sample_id')
        unique(self.audio, 'path')
        records = unique([*self.measurements, *self.predictions, *self.annotations, *self.reviews, *self.labels], 'id')
        for asset in self.audio:
            expected = f'synthetic:{self.collection_id}:{asset.attempt_id}:{asset.output_index}'
            if asset.sample_id != expected or asset.attempt_id not in attempts:
                raise ValueError('audio identity/attempt mismatch')
            if asset.parent_id:
                parent = assets.get(asset.parent_id)
                if parent is None or parent.parent_id is not None or parent.attempt_id != asset.attempt_id:
                    raise ValueError('derivative requires original parent in same attempt')
            elif asset.technical_state == 'usable' and outcomes[asset.attempt_id] != 'usable':
                raise ValueError('usable original requires usable attempt')
            elif outcomes[asset.attempt_id] in ('scheduled', 'generation_failed'):
                raise ValueError('audio cannot belong to unexecuted/failed generation')
        for attempt in self.attempts:
            if attempt.state == 'usable' and not any(a.attempt_id == attempt.request.attempt_id and a.parent_id is None and a.technical_state == 'usable' for a in self.audio):
                raise ValueError('usable attempt requires original usable audio')
        for record in records.values():
            asset = assets.get(record.sample_id)
            if asset is None or asset.audio_sha256 != record.audio_sha256:
                raise ValueError('evidence audio identity/hash mismatch')
        def reference(owner, ref, types):
            target = records.get(ref)
            if not isinstance(target, types) or (target.sample_id, target.audio_sha256) != (owner.sample_id, owner.audio_sha256):
                raise ValueError('dangling or incompatible evidence reference')
            return target
        for prediction in self.predictions:
            reference(prediction, prediction.measurements_id, Measurements)
        for annotation in self.annotations:
            if assets[annotation.sample_id].technical_state != 'usable':
                raise ValueError('audio annotation requires technically usable audio')
        for review in self.reviews:
            for ref in review.annotation_ids:
                reference(review, ref, Annotation)
            if review.state == 'resolved' and not any(reference(review, ref, Annotation).value == review.value for ref in review.annotation_ids):
                raise ValueError('review resolution requires supporting observation')
            if any(reference(review, ref, Annotation).field != review.field for ref in review.annotation_ids):
                raise ValueError('review field mismatch')
        for label in self.labels:
            for ref in label.evidence_ids:
                types = {'measurement': Measurements, 'prediction': GeneratedPrediction,
                         'independent': Review, 'none': (Annotation, Review)}[label.source]
                target = reference(label, ref, types)
                if label.source == 'independent' and (target.field != label.field or target.value != label.value or (label.state == 'independent' and target.state != 'resolved')):
                    raise ValueError('independent label requires matching resolved review')
                if label.source == 'measurement':
                    name = 'estimated_bpm' if label.field == 'bpm' else label.field
                    measurement = getattr(target, name, None)
                    if measurement is None or measurement.value != label.value:
                        raise ValueError('label differs from measurement')
                if label.source == 'prediction' and (label.field != 'role' or target.role.decision != label.value):
                    raise ValueError('label differs from predicted decision')
        for rows in (self.labels, self.reviews):
            seen, children, heads = {}, set(), set()
            for row in rows:
                if row.supersedes:
                    old = seen.get(row.supersedes)
                    if old is None or old.id in children or (old.sample_id, old.field) != (row.sample_id, row.field):
                        raise ValueError('history must be ordered, same-field and nonbranching')
                    children.add(old.id)
                    heads.remove((old.sample_id, old.field))
                if (row.sample_id, row.field) in heads:
                    raise ValueError('multiple current decisions require supersedes')
                heads.add((row.sample_id, row.field))
                seen[row.id] = row
        unique(self.dispositions, 'sample_id')
        if any(d.sample_id not in assets for d in self.dispositions):
            raise ValueError('dangling disposition')
        return self
