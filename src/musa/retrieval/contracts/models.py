"""Version 1 portable retrieval contracts (Pydantic 2)."""
from __future__ import annotations

from pathlib import Path
import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, AfterValidator, TypeAdapter, field_validator, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)


Number = Annotated[float, Field(strict=True, allow_inf_nan=False)]
Positive = Annotated[Number, Field(gt=0)]
Nonnegative = Annotated[Number, Field(ge=0)]
Count = Annotated[int, Field(ge=0)]
Sha256 = Annotated[str, Field(pattern=r'^[0-9a-f]{64}$')]
SampleID = Annotated[str, Field(pattern=r'^fsld:[1-9][0-9]*$')]
Nonblank = Annotated[str, Field(min_length=1), AfterValidator(lambda v: v if v.strip() else _raise('blank string'))]
Role = Literal['bass', 'drums', 'keys', 'lead']


def _raise(message):
    raise ValueError(message)


def portable_path(value: str) -> str:
    if (not value or any(ord(c) < 32 for c in value) or '\\' in value or ':' in value or value.startswith('/')
            or any(p in ('', '.', '..') for p in value.split('/'))):
        raise ValueError('expected a relative POSIX path without traversal or drive prefix')
    return value


RelativePath = Annotated[str, AfterValidator(portable_path)]


def resolve_path(root: Path, relative: str) -> Path:
    path = (root.resolve() / portable_path(relative)).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('path escapes supplied root')
    return path


def normalize_key(value: str) -> str:
    value = value.strip()
    if not re.fullmatch(r'[A-Ga-g](?:#|[bB])?[mM]?', value):
        raise ValueError('expected exact tonic with optional accidental and minor m')
    return value[0].upper() + value[1:].lower()


Key = Annotated[str, AfterValidator(normalize_key)]


class Bounds(Contract):
    lower: Nonnegative | None = None
    upper: Nonnegative | None = None

    @model_validator(mode='after')
    def ordered(self):
        if self.lower is None and self.upper is None:
            raise ValueError('at least one bound required')
        if self.lower is not None and self.upper is not None and self.lower > self.upper:
            raise ValueError('reversed bounds')
        return self


class LFERBounds(Bounds):
    lower: Annotated[Number, Field(ge=0, le=1)] | None = None
    upper: Annotated[Number, Field(ge=0, le=1)] | None = None


class Tempo(Contract):
    target: Positive
    tolerance: Annotated[Number, Field(ge=0, le=1)] = 0.04
    half_double: bool = False

    def matching_multiplier(self, candidate: float) -> float | None:
        """Inclusive relative bounds; candidate is in the candidate's native BPM."""
        candidate = float(PositiveAdapter.validate_python(candidate))
        for multiplier in ((1.0, 0.5, 2.0) if self.half_double else (1.0,)):
            if self.target * (1-self.tolerance) <= candidate * multiplier <= self.target * (1+self.tolerance):
                return multiplier
        return None


PositiveAdapter = TypeAdapter(Positive)


class Query(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    language: Literal['en'] = 'en'
    text: str | None = None
    role: Role | None = None
    bpm: Tempo | None = None
    key: Key | None = None
    lfer: LFERBounds | None = None
    spectral_centroid_hz: Bounds | None = None
    rms_mean: Bounds | None = None
    top_k: Annotated[int, Field(gt=0)] = 5

    @field_validator('text')
    @classmethod
    def trim_text(cls, value):
        return value.strip() or None if value is not None else None

    @model_validator(mode='after')
    def meaningful(self):
        if not any(getattr(self, f) is not None for f in ('text','role','bpm','key','lfer','spectral_centroid_hz','rms_mean')):
            raise ValueError('text or a constraint is required')
        return self


class Provenance(Contract):
    source: Nonblank
    reference: Nonblank
    row: Count
    transformation: Nonblank
    evaluation_eligible: bool | None = None
    exclusion_reasons: list[Nonblank] = Field(default_factory=list)
    policy_version: Nonblank | None = None


class Membership(Contract):
    sample_id: SampleID
    catalog: Literal['proxy', 'full']
    row: Count
    legacy_id: Nonblank
    audio_path: RelativePath
    role: Nonblank
    bpm: Positive | None
    key: Key | None
    text_tags: str
    labels: dict[Literal['role', 'bpm', 'key'], Provenance]

    @model_validator(mode='after')
    def label_coverage(self):
        if set(self.labels) != {'role','bpm','key'}:
            raise ValueError('all label provenance required')
        return self


class Sample(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    sample_id: SampleID
    source_sound_id: Annotated[int, Field(gt=0)]
    audio_sha256: Sha256
    memberships: list[Membership] = Field(min_length=1)

    @model_validator(mode='after')
    def identity(self):
        if self.sample_id != f'fsld:{self.source_sound_id}':
            raise ValueError('canonical/source ID mismatch')
        if any(m.sample_id != self.sample_id for m in self.memberships):
            raise ValueError('membership canonical ID mismatch')
        catalogs = [m.catalog for m in self.memberships]
        if len(catalogs) != len(set(catalogs)):
            raise ValueError('duplicate catalog membership')
        return self


class Measurement(Contract):
    value: Number | None
    provenance: Provenance
    failure_reason: Nonblank | None = None

    @model_validator(mode='after')
    def failure(self):
        if (self.value is None) != (self.failure_reason is not None):
            raise ValueError('missing value requires a failure reason; success must not have one')
        return self


class ChromaMeasurement(Contract):
    value: Annotated[list[Nonnegative], Field(min_length=12, max_length=12)] | None
    provenance: Provenance
    failure_reason: Nonblank | None = None

    @model_validator(mode='after')
    def failure(self):
        if (self.value is None) != (self.failure_reason is not None):
            raise ValueError('missing chroma requires failure reason; success must not have one')
        return self


class Descriptors(Contract):
    sample_id: SampleID
    audio_sha256: Sha256
    estimated_bpm: Measurement
    lfer: Measurement
    spectral_centroid_hz: Measurement
    rms_mean: Measurement
    chroma: ChromaMeasurement | None = None

    @model_validator(mode='after')
    def domains(self):
        for name in ('estimated_bpm','lfer','spectral_centroid_hz','rms_mean'):
            value = getattr(self, name).value
            if value is not None and (value < 0 or (name == 'estimated_bpm' and value == 0) or (name == 'lfer' and value > 1)):
                raise ValueError(f'invalid {name}')
        return self


ConstraintName = Literal['role','bpm','key','lfer','spectral_centroid_hz','rms_mean']


class Observation(Contract):
    field: ConstraintName
    status: Literal['passed','failed','missing']
    value: Number | str | None
    source: Nonblank | None
    tempo_multiplier: Literal[0.5, 1.0, 2.0] | None = None
    reason: Nonblank | None = None

    @field_validator('tempo_multiplier', mode='before')
    @classmethod
    def numeric_multiplier(cls, value):
        if value is not None and type(value) not in (float, int):
            raise ValueError('multiplier must be numeric')
        return value

    @model_validator(mode='after')
    def consistent(self):
        if self.status == 'missing' and self.value is not None:
            raise ValueError('missing observation has a value')
        if self.status != 'missing' and (self.value is None or self.source is None):
            raise ValueError('observed value and source required')
        if self.status != 'passed' and self.reason is None:
            raise ValueError('missing/failed observations need reasons')
        if self.tempo_multiplier is not None and self.field != 'bpm':
            raise ValueError('multiplier only applies to BPM')
        return self


class RankedResult(Contract):
    sample_id: SampleID
    audio_path: RelativePath
    rank: Annotated[int, Field(gt=0)]
    dense_score: Number | None = None
    bm25_score: Number | None = None
    fused_score: Number | None = None
    labels: Membership
    descriptors: Descriptors | None = None
    observations: list[Observation]

    @model_validator(mode='after')
    def identity(self):
        if self.sample_id != self.labels.sample_id:
            raise ValueError('label canonical ID mismatch')
        if self.audio_path != self.labels.audio_path:
            raise ValueError('membership audio path mismatch')
        if self.descriptors and self.descriptors.sample_id != self.sample_id:
            raise ValueError('descriptor ID mismatch')
        return self


class AggregateDiagnostic(Contract):
    field: ConstraintName
    passed: Count
    failed: Count
    missing: Count


class Response(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    query: Query
    artifact_references: list[Nonblank] = Field(min_length=1)
    configuration_reference: Nonblank
    ranking_score: Literal['dense_score','bm25_score','fused_score'] | None
    candidate_count: Count
    results: list[RankedResult]
    diagnostics: list[AggregateDiagnostic]

    @model_validator(mode='after')
    def consistent(self):
        requested = {f for f in ('role','bpm','key','lfer','spectral_centroid_hz','rms_mean') if getattr(self.query,f) is not None}
        if len(self.results) > self.query.top_k or len(self.results) > self.candidate_count:
            raise ValueError('too many results')
        ids = [r.sample_id for r in self.results]
        if len(ids) != len(set(ids)) or [r.rank for r in self.results] != list(range(1,len(ids)+1)):
            raise ValueError('duplicate IDs or noncontiguous ranks')
        if len(self.diagnostics) != len(requested) or {d.field for d in self.diagnostics} != requested:
            raise ValueError('aggregate diagnostics must cover requested constraints')
        for d in self.diagnostics:
            if d.passed < len(self.results):
                raise ValueError('passed count is smaller than returned results')
            if d.passed+d.failed+d.missing != self.candidate_count:
                raise ValueError('diagnostic counts do not cover candidates')
        for r in self.results:
            if len(r.observations) != len(requested) or {o.field for o in r.observations} != requested or any(o.status != 'passed' for o in r.observations):
                raise ValueError('returned results must pass every requested constraint')
        if self.ranking_score:
            if any(getattr(r,self.ranking_score) is None for r in self.results):
                raise ValueError('ranking score missing')
            expected = sorted(self.results,key=lambda r: (-getattr(r,self.ranking_score),r.sample_id))
        else:
            expected = sorted(self.results,key=lambda r:r.sample_id)
        if ids != [r.sample_id for r in expected]:
            raise ValueError('results violate deterministic ordering')
        return self


def preferred_bpm(membership: Membership, descriptors: Descriptors | None = None) -> tuple[float | None, str | None]:
    """Annotated catalog BPM takes precedence; eligibility is an independent flag."""
    if membership.bpm is not None:
        return membership.bpm, 'annotated'
    if descriptors is not None and descriptors.estimated_bpm.value is not None:
        return descriptors.estimated_bpm.value, 'estimated'
    return None, None
