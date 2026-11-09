"""Versioned generated-audio records. Intent and predictions are never references."""
from typing import Annotated, Literal
from datetime import datetime

from pydantic import Field, TypeAdapter, model_validator
from musa.retrieval.contracts.models import (
    Contract, Nonblank, Sha256, Role, Key, Positive, Nonnegative, Number,
    Measurement, ChromaMeasurement, Descriptors, RelativePath,
)
from musa.retrieval.contracts.artifacts import FileReference, configuration_hash
from musa.screening.models import RolePrediction, Producer, KeyEstimate, NativeDiagnostics

Token = Annotated[str, Field(pattern=r'^[a-zA-Z0-9][a-zA-Z0-9_-]*$')]
SyntheticID = Annotated[str, Field(pattern=r'^synthetic:[a-zA-Z0-9][a-zA-Z0-9_-]*:[a-zA-Z0-9][a-zA-Z0-9_-]*$')]
FieldName = Literal['role', 'bpm', 'key', 'instrument', 'lfer', 'spectral_centroid_hz', 'rms_mean']
RolePresence = Literal['present', 'absent', 'unknown']


class Record(Contract):
    schema_version: Literal['musa-generated-1.0.0'] = 'musa-generated-1.0.0'
    record_id: Token


class Request(Record):
    kind: Literal['request'] = 'request'
    attempt_id: Token
    family_id: Token
    prompt_template: Literal['A', 'B'] = 'A'
    requested_role: Role
    requested_bpm: Positive
    requested_key: Key | None = None
    requested_timbre: Nonblank
    timbre_condition: Literal['A', 'B']
    seed: Annotated[int, Field(ge=0)]
    requested_duration_seconds: Positive
    prompt: Nonblank | None = None  # exact serialized prompt pinned before execution


class Generator(Contract):
    identifier: Nonblank
    revision: Nonblank
    checkpoint_sha256: Sha256
    license_reference: Nonblank
    environment: FileReference
    configuration: dict
    configuration_sha256: Sha256
    device: Nonblank

    @model_validator(mode='after')
    def integrity(self):
        if configuration_hash(self.configuration) != self.configuration_sha256:
            raise ValueError('generator configuration hash mismatch')
        return self


AttemptState = Literal['scheduled', 'running', 'usable', 'generation_failed', 'decode_failed', 'interrupted_uncertain']


class Event(Record):
    kind: Literal['event'] = 'event'
    sample_id: SyntheticID
    sequence: Annotated[int, Field(ge=0)]
    occurred_at: datetime
    state: AttemptState
    reason: Nonblank | None = None
    diagnostic_retry_of: Token | None = None
    output: FileReference | None = None

    @model_validator(mode='after')
    def failure(self):
        if self.occurred_at.tzinfo is None:
            raise ValueError('event time needs timezone')
        if self.state in ('generation_failed', 'decode_failed', 'interrupted_uncertain') and not self.reason:
            raise ValueError('failure/uncertainty needs reason')
        return self


class Attempt(Record):
    kind: Literal['attempt'] = 'attempt'
    sample_id: SyntheticID
    attempt_id: Token
    request_id: Token
    family_id: Token
    state: AttemptState
    generator: Generator | None = None
    event_ids: list[Token] = Field(default_factory=list)
    audio_id: Token | None = None
    technical_usable: bool = False
    semantic_disposition: Literal['unassessed', 'accepted', 'uncertain', 'rejected'] = 'unassessed'
    review_id: Token | None = None

    @model_validator(mode='after')
    def outcome(self):
        if self.state != 'scheduled' and self.generator is None:
            raise ValueError('execution requires generator provenance')
        if self.technical_usable != (self.state == 'usable'):
            raise ValueError('technical usability must match decoded outcome')
        if (self.audio_id is not None) != self.technical_usable:
            raise ValueError('usable attempt requires immutable decoded audio')
        if self.semantic_disposition != 'unassessed' and (not self.technical_usable or not self.review_id):
            raise ValueError('semantic disposition requires usable audio and review')
        return self


class Audio(Record):
    kind: Literal['audio'] = 'audio'
    sample_id: SyntheticID
    file: FileReference
    sample_rate: Annotated[int, Field(gt=0)]
    channels: Annotated[int, Field(gt=0)]
    frames: Annotated[int, Field(gt=0)]
    duration_seconds: Positive
    finite_pcm_verified: Literal[True]
    parent_id: Token | None = None
    transformation: Nonblank | None = None
    configuration: dict = Field(default_factory=dict)

    @model_validator(mode='after')
    def derived(self):
        configuration_hash(self.configuration)
        if (self.parent_id is None) != (self.transformation is None):
            raise ValueError('derived audio requires parent and transformation')
        if abs(self.duration_seconds - self.frames / self.sample_rate) > 1e-6:
            raise ValueError('duration/frame mismatch')
        return self


class AudioRecord(Record):
    sample_id: SyntheticID
    audio_id: Token
    audio_sha256: Sha256


class GeneratedDescriptors(AudioRecord):
    kind: Literal['descriptors'] = 'descriptors'
    producer_reference: Nonblank
    preprocessing: dict
    estimated_bpm: Measurement
    lfer: Measurement
    spectral_centroid_hz: Measurement
    rms_mean: Measurement
    chroma: ChromaMeasurement | None = None

    @model_validator(mode='after')
    def domains(self):
        Descriptors.domains(self)
        configuration_hash(self.preprocessing)
        return self


class GeneratedPrediction(AudioRecord):
    kind: Literal['prediction'] = 'prediction'
    producer: Producer
    role: RolePrediction
    descriptor_id: Token
    key_estimate: KeyEstimate = Field(default_factory=KeyEstimate)
    native_diagnostics: NativeDiagnostics = Field(default_factory=NativeDiagnostics)
    experimental: Literal[True] = True


def validate_value(field, value):
    if value is None:
        return
    if field == 'role':
        TypeAdapter(Role).validate_python(value, strict=True)
    elif field == 'key':
        if TypeAdapter(Key).validate_python(value, strict=True) != value:
            raise ValueError('key must use normalized exact spelling')
    elif field == 'instrument':
        TypeAdapter(Nonblank).validate_python(value, strict=True)
    else:
        TypeAdapter(Positive if field == 'bpm' else Nonnegative).validate_python(value, strict=True)
        if field == 'lfer' and value > 1:
            raise ValueError('LFER outside [0,1]')


class Annotation(AudioRecord):
    kind: Literal['annotation'] = 'annotation'
    field: FieldName
    value: Number | str | None
    observer: Nonblank  # opaque identity, no private participant information
    method: Nonblank
    resource_addendum: FileReference
    observed_at: datetime
    audio_only: Literal[True]
    state: Literal['known', 'multiple', 'ambiguous', 'unknown', 'out_of_taxonomy']
    roles: list[Role] = Field(default_factory=list)
    role_presence: dict[Role, RolePresence] | None = None
    raw_observation: Nonblank
    uncertainty: Nonblank | None = None

    @model_validator(mode='after')
    def observation(self):
        validate_value(self.field, self.value)
        if self.observed_at.tzinfo is None:
            raise ValueError('annotation time needs timezone')
        if (self.value is not None) != (self.state == 'known'):
            raise ValueError('only known observations have scalar values')
        if len(self.roles) != len(set(self.roles)):
            raise ValueError('duplicate roles')
        if self.field != 'role' and (self.roles or self.state == 'multiple'):
            raise ValueError('role lists and multiple-role state only apply to role observations')
        if self.role_presence is not None:
            if self.field != 'role' or set(self.role_presence) != {'bass', 'drums', 'keys', 'lead'}:
                raise ValueError('role presence must explicitly cover all four roles')
            present = {role for role, status in self.role_presence.items() if status == 'present'}
            if present != set(self.roles):
                raise ValueError('role list must match explicit present observations')
        if self.field == 'role':
            if self.state == 'known' and self.roles != [self.value]:
                raise ValueError('known role requires one matching role')
            if self.state == 'multiple' and len(self.roles) < 2:
                raise ValueError('multiple roles require at least two')
        return self


class Review(AudioRecord):
    kind: Literal['review'] = 'review'
    annotation_ids: list[Token] = Field(min_length=1)
    reviewer: Nonblank
    reviewed_at: datetime
    policy: FileReference
    disposition: Literal['accepted', 'uncertain', 'rejected']
    reason: Nonblank

    @model_validator(mode='after')
    def time(self):
        if self.reviewed_at.tzinfo is None:
            raise ValueError('review time needs timezone')
        return self


class FieldLabel(AudioRecord):
    kind: Literal['label'] = 'label'
    field: FieldName
    value: Number | str | None
    source: Literal['none', 'measurement', 'experimental_prediction', 'independent_annotation']
    state: Literal['unresolved', 'failed', 'measurement', 'provisional', 'silver', 'independent']
    evidence_ids: list[Token]
    policy: FileReference
    eligible: bool
    exclusion_reasons: list[Nonblank]
    version: Annotated[int, Field(gt=0)]
    supersedes: Token | None = None

    @model_validator(mode='after')
    def label(self):
        validate_value(self.field, self.value)
        if self.state in ('unresolved', 'failed') and self.value is not None:
            raise ValueError('unresolved/failed labels must be null')
        if self.state not in ('unresolved', 'failed') and self.value is None:
            raise ValueError('resolved labels require value')
        if self.eligible and (self.value is None or self.state != 'independent'):
            raise ValueError('only independently supported labels are evaluation eligible')
        if self.eligible == bool(self.exclusion_reasons):
            raise ValueError('ineligible fields require exclusion reasons; eligible fields have none')
        sources = {'measurement': 'measurement', 'provisional': 'experimental_prediction',
                   'silver': 'experimental_prediction', 'independent': 'independent_annotation'}
        if self.state in sources and self.source != sources[self.state]:
            raise ValueError('label state/source mismatch')
        if self.state not in ('unresolved', 'failed') and not self.evidence_ids:
            raise ValueError('resolved labels require evidence')
        if (self.version == 1) != (self.supersedes is None):
            raise ValueError('label versions require predecessor')
        return self


AnyRecord = Annotated[Request | Event | Attempt | Audio | GeneratedDescriptors |
                      GeneratedPrediction | Annotation | Review | FieldLabel, Field(discriminator='kind')]
RecordAdapter = TypeAdapter(AnyRecord)
