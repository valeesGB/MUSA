"""Strict, catalog-specific eligibility before ranking; no implicit relaxation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Sequence

from .contracts import (
    AggregateDiagnostic, Descriptors, Membership, Observation, Query, Sample,
    preferred_bpm,
)

FIELDS = ('role', 'bpm', 'key', 'lfer', 'spectral_centroid_hz', 'rms_mean')


@dataclass(frozen=True)
class FilterCandidate:
    """One catalog membership and all requested constraint observations."""

    sample: Sample
    labels: Membership
    descriptors: Descriptors | None
    observations: tuple[Observation, ...]

    @property
    def sample_id(self) -> str:
        return self.sample.sample_id

    @property
    def eligible(self) -> bool:
        return all(o.status == 'passed' for o in self.observations)


@dataclass(frozen=True)
class FilterOutcome:
    """Complete evaluations (including rejected rows) and independent counts."""

    candidates: tuple[FilterCandidate, ...]
    diagnostics: tuple[AggregateDiagnostic, ...]

    @property
    def candidate_count(self) -> int:
        return len(self.candidates)

    @property
    def eligible(self) -> tuple[FilterCandidate, ...]:
        return tuple(c for c in self.candidates if c.eligible)


def filter_candidates(
    query: Query,
    samples: Sequence[Sample],
    *,
    catalog: Literal['proxy', 'full'],
    descriptors: Sequence[Descriptors] = (),
) -> FilterOutcome:
    """Evaluate all constraints independently, retaining provenance and failures.

    Samples without the selected membership are outside the candidate universe.
    Descriptors may cover any subset of supplied samples, but unknown IDs, duplicate
    IDs and hash disagreements are errors. No top_k truncation occurs here.
    Revalidation also rejects accidentally mutated or model_construct inputs.
    """
    query = Query.model_validate(query.model_dump())
    if catalog not in ('proxy', 'full'):
        raise ValueError('catalog must be proxy or full')
    sample_map = {}
    for raw in samples:
        sample = Sample.model_validate(raw.model_dump())
        if sample.sample_id in sample_map:
            raise ValueError(f'duplicate sample ID: {sample.sample_id}')
        sample_map[sample.sample_id] = sample
    descriptor_map = {}
    for raw in descriptors:
        descriptor = Descriptors.model_validate(raw.model_dump())
        sid = descriptor.sample_id
        if sid in descriptor_map:
            raise ValueError(f'duplicate descriptor ID: {sid}')
        if sid not in sample_map:
            raise ValueError(f'unknown descriptor ID: {sid}')
        if descriptor.audio_sha256 != sample_map[sid].audio_sha256:
            raise ValueError(f'descriptor audio hash mismatch: {sid}')
        descriptor_map[sid] = descriptor
    requested = [f for f in FIELDS if getattr(query, f) is not None]
    evaluated = []
    for sid, sample in sorted(sample_map.items()):
        labels = next((m for m in sample.memberships if m.catalog == catalog), None)
        if labels is None:
            continue
        descriptor = descriptor_map.get(sid)
        observations = tuple(_observe(query, field, labels, descriptor) for field in requested)
        evaluated.append(FilterCandidate(sample, labels, descriptor, observations))
    diagnostics = tuple(AggregateDiagnostic(
        field=field,
        **{status: sum(o.status == status for c in evaluated for o in c.observations if o.field == field)
           for status in ('passed', 'failed', 'missing')},
    ) for field in requested)
    return FilterOutcome(tuple(evaluated), diagnostics)


def _observe(query, field, labels, descriptors):
    multiplier = None
    reason = None
    if field in ('role', 'key'):
        value = getattr(labels, field)
        source = labels.labels[field].source
        passed = value == getattr(query, field)
        if value is None:
            reason = f'catalog {field} unavailable'
    elif field == 'bpm':
        value, source = preferred_bpm(labels, descriptors)
        if value is not None:
            multiplier = query.bpm.matching_multiplier(value)
        passed = multiplier is not None
        if value is None:
            reason = (descriptors.estimated_bpm.failure_reason if descriptors else
                      'annotated BPM and descriptor row unavailable')
    else:
        measurement = getattr(descriptors, field) if descriptors else None
        value = measurement.value if measurement else None
        source = measurement.provenance.source if measurement else None
        bounds = getattr(query, field)
        passed = value is not None and (bounds.lower is None or value >= bounds.lower) and (bounds.upper is None or value <= bounds.upper)
        if value is None:
            reason = measurement.failure_reason if measurement else 'descriptor row unavailable'
    status = 'missing' if value is None else 'passed' if passed else 'failed'
    return Observation(field=field, status=status, value=value, source=source,
                       tempo_multiplier=multiplier,
                       reason=reason if status == 'missing' else f'{field} outside requested constraint' if status == 'failed' else None)
