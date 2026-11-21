"""Strict Pydantic v2 contracts for MUSA's read-only retrieval MCP server."""
from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from musa.retrieval.contracts.models import (
    AggregateDiagnostic,
    Contract,
    Count,
    Descriptors,
    Membership,
    Nonblank,
    Number,
    Observation,
    Positive,
    Query,
    RelativePath,
    SampleID,
)


class CatalogStatus(Contract):
    """Read-only summary of the loaded retrieval engine and portable artifacts."""

    schema_version: Literal['1.0.0'] = '1.0.0'
    catalog: Literal['proxy', 'full']
    bundle_dir: Nonblank
    audio_root: Nonblank
    artifact_references: list[Nonblank] = Field(min_length=1)
    candidate_count: Count
    encoder_loaded: bool
    encoder_verified: bool
    descriptors_loaded: bool
    artifact_failure_count: Count


class ReaperLoopEntry(Contract):
    """Single loop entry matching xDarkzx/Reaper-MCP's load_loops JSON schema."""

    track_name: Nonblank
    file_path: Nonblank
    position_sec: Annotated[Number, Field(ge=0)] = 0.0
    source_bpm: Positive | None = None
    match_tempo: bool = True


class McpRankedResult(Contract):
    """RankedResult augmented with an absolute local WAV path and effective BPM."""

    sample_id: SampleID
    audio_path: RelativePath
    resolved_audio_path: Nonblank
    rank: Annotated[int, Field(gt=0)]
    dense_score: Number | None = None
    bm25_score: Number | None = None
    fused_score: Number | None = None
    effective_bpm: Positive | None = None
    effective_bpm_source: Literal['annotated', 'estimated'] | None = None
    labels: Membership
    descriptors: Descriptors | None = None
    observations: list[Observation]

    def to_reaper_loop_entry(
        self,
        *,
        track_name: str | None = None,
        position_sec: float = 0.0,
        match_tempo: bool = True,
    ) -> ReaperLoopEntry:
        """Convert this hit into a validated xDarkzx/Reaper-MCP load_loops entry."""
        return ReaperLoopEntry(
            track_name=track_name or self.labels.role,
            file_path=self.resolved_audio_path,
            position_sec=float(position_sec),
            source_bpm=self.effective_bpm,
            match_tempo=match_tempo,
        )


class McpRetrieveResponse(Contract):
    """Validated MCP retrieval response preserving strict Response invariants."""

    schema_version: Literal['1.0.0'] = '1.0.0'
    catalog: Literal['proxy', 'full']
    query: Query
    artifact_references: list[Nonblank] = Field(min_length=1)
    configuration_reference: Nonblank
    ranking_score: Literal['dense_score', 'bm25_score', 'fused_score'] | None
    candidate_count: Count
    results: list[McpRankedResult]
    diagnostics: list[AggregateDiagnostic]
