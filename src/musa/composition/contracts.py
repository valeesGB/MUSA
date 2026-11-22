"""Strict Pydantic v2 contracts for MUSA's LLM Query Planner and Composition Engine."""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field, model_validator

from musa.mcp.contracts import ReaperLoopEntry
from musa.retrieval.contracts.models import (
    Contract,
    Count,
    Key,
    Nonblank,
    Number,
    Positive,
    Query,
    Role,
    SampleID,
)

VolumeDb = Annotated[Number, Field(ge=-60.0, le=12.0)]
PanValue = Annotated[Number, Field(ge=-1.0, le=1.0)]
SelectionMode = Literal['playrate_aware', 'top1']
CompositionErrorCode = Literal[
    'no_eligible_loops',
    'missing_audio_file',
    'missing_role_response',
    'invalid_duration',
]


class SectionSpec(Contract):
    """Named musical section on a zero-based bar grid [start_bar, end_bar)."""

    name: Nonblank
    start_bar: Annotated[int, Field(ge=0)]
    end_bar: Annotated[int, Field(gt=0)]
    active_roles: list[Role] = Field(min_length=1)

    @model_validator(mode='after')
    def valid_section(self) -> SectionSpec:
        if self.end_bar <= self.start_bar:
            raise ValueError('end_bar must be > start_bar')
        if len(self.active_roles) != len(set(self.active_roles)):
            raise ValueError('duplicate active_roles in section')
        return self

    @property
    def length_bars(self) -> int:
        return self.end_bar - self.start_bar


class TrackQuerySpec(Contract):
    """Single musical role slot emitted by the LLM Query Planner."""

    role: Role
    track_name: Nonblank | None = None
    query: Query
    volume_db: VolumeDb | None = None
    pan: PanValue | None = None
    frozen: bool = False

    @model_validator(mode='after')
    def role_consistency(self) -> TrackQuerySpec:
        if self.query.role is not None and self.query.role != self.role:
            raise ValueError('TrackQuerySpec.role must match query.role')
        return self

    @property
    def effective_track_name(self) -> str:
        return self.track_name or self.role

    def resolved_query(self) -> Query:
        """Return a validated Query guaranteed to carry this track's strict role."""
        if self.query.role == self.role:
            return self.query
        data = self.query.model_dump()
        data['role'] = self.role
        return Query.model_validate(data)


class ArrangementPlan(Contract):
    """Validated multi-track arrangement plan emitted by the LLM Query Planner."""

    schema_version: Literal['1.0.0'] = '1.0.0'
    user_prompt: Nonblank
    project_bpm: Positive
    beats_per_bar: Annotated[int, Field(ge=1, le=16)] = 4
    key: Key | None = None
    total_bars: Annotated[int, Field(gt=0)]
    sections: list[SectionSpec] = Field(min_length=1)
    tracks: list[TrackQuerySpec] = Field(min_length=1)
    rationale: Nonblank | None = None

    @model_validator(mode='after')
    def plan_consistency(self) -> ArrangementPlan:
        track_roles = [t.role for t in self.tracks]
        if len(track_roles) != len(set(track_roles)):
            raise ValueError('duplicate track roles in ArrangementPlan')
        track_role_set = set(track_roles)

        role_ranges: dict[Role, list[tuple[int, int, str]]] = {}
        for section in self.sections:
            if section.end_bar > self.total_bars:
                raise ValueError(
                    f'section {section.name!r} end_bar ({section.end_bar}) exceeds total_bars ({self.total_bars})'
                )
            for role in section.active_roles:
                if role not in track_role_set:
                    raise ValueError(
                        f'section {section.name!r} references role {role!r} missing from tracks'
                    )
                role_ranges.setdefault(role, []).append((section.start_bar, section.end_bar, section.name))

        for role, spans in role_ranges.items():
            ordered = sorted(spans, key=lambda item: (item[0], item[1]))
            for prev, curr in zip(ordered, ordered[1:]):
                if curr[0] < prev[1]:
                    raise ValueError(
                        f'overlapping sections {prev[2]!r} and {curr[2]!r} for role {role!r}'
                    )
        return self

    def track_by_role(self, role: Role) -> TrackQuerySpec:
        for track in self.tracks:
            if track.role == role:
                return track
        raise KeyError(f'role not in plan: {role}')


class ClipPlacementOp(Contract):
    """Deterministic REAPER placement, tiling, and trim spec for one track in one section."""

    section_name: Nonblank
    role: Role
    track_name: Nonblank
    sample_id: SampleID
    retrieval_rank: Annotated[int, Field(gt=0)]
    loop_entry: ReaperLoopEntry
    raw_duration_sec: Positive
    effective_playrate: Positive
    stretched_duration_sec: Positive
    duplicate_count: Count = 0
    trim_length_sec: Positive | None = None

    @model_validator(mode='after')
    def tiling_or_trim(self) -> ClipPlacementOp:
        if self.duplicate_count > 0 and self.trim_length_sec is not None:
            raise ValueError('placement cannot set both duplicate_count > 0 and trim_length_sec')
        return self


class TrackMixOp(Contract):
    """Deterministic mixer level and stereo pan setting for one REAPER track."""

    track_name: Nonblank
    role: Role
    volume_db: VolumeDb
    pan: PanValue = 0.0


class CompositionError(Contract):
    """Explicit failure record preserving strict constraints without silent relaxation."""

    role: Role
    section_name: Nonblank | None = None
    code: CompositionErrorCode
    message: Nonblank


class CompositionTimeline(Contract):
    """Complete deterministic arrangement ready for REAPER MCP execution or offline replay."""

    schema_version: Literal['1.0.0'] = '1.0.0'
    selection_mode: SelectionMode = 'playrate_aware'
    project_bpm: Positive
    beats_per_bar: Annotated[int, Field(ge=1, le=16)] = 4
    total_bars: Annotated[int, Field(gt=0)]
    placements: list[ClipPlacementOp]
    mix_ops: list[TrackMixOp]
    errors: list[CompositionError] = Field(default_factory=list)

    @model_validator(mode='after')
    def unique_mix_tracks(self) -> CompositionTimeline:
        names = [m.track_name for m in self.mix_ops]
        if len(names) != len(set(names)):
            raise ValueError('duplicate track_name in mix_ops')
        return self
