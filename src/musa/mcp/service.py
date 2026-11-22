"""Reusable read-only service layer backing MUSA's retrieval MCP tools."""
from __future__ import annotations

from contextlib import redirect_stdout
import sys
from typing import Any

from musa.retrieval.contracts import (
    Bounds,
    LFERBounds,
    Query,
    Tempo,
    preferred_bpm,
    resolve_path,
)
from musa.retrieval.engine import RetrievalEngine

from .contracts import CatalogStatus, McpRankedResult, McpRetrieveResponse


def build_query(
    *,
    text: str | None = None,
    role: str | None = None,
    bpm_target: float | None = None,
    bpm_tolerance: float = 0.04,
    bpm_half_double: bool = False,
    key: str | None = None,
    lfer_min: float | None = None,
    lfer_max: float | None = None,
    spectral_centroid_min_hz: float | None = None,
    spectral_centroid_max_hz: float | None = None,
    rms_mean_min: float | None = None,
    rms_mean_max: float | None = None,
    top_k: int = 5,
) -> Query:
    """Validate flat tool arguments into MUSA's strict Query contract."""
    bpm = (
        Tempo(
            target=float(bpm_target),
            tolerance=float(bpm_tolerance),
            half_double=bool(bpm_half_double),
        )
        if bpm_target is not None
        else None
    )
    lfer = (
        LFERBounds(
            lower=float(lfer_min) if lfer_min is not None else None,
            upper=float(lfer_max) if lfer_max is not None else None,
        )
        if (lfer_min is not None or lfer_max is not None)
        else None
    )
    spectral_centroid_hz = (
        Bounds(
            lower=float(spectral_centroid_min_hz) if spectral_centroid_min_hz is not None else None,
            upper=float(spectral_centroid_max_hz) if spectral_centroid_max_hz is not None else None,
        )
        if (spectral_centroid_min_hz is not None or spectral_centroid_max_hz is not None)
        else None
    )
    rms_mean = (
        Bounds(
            lower=float(rms_mean_min) if rms_mean_min is not None else None,
            upper=float(rms_mean_max) if rms_mean_max is not None else None,
        )
        if (rms_mean_min is not None or rms_mean_max is not None)
        else None
    )
    return Query(
        text=text,
        role=role,
        bpm=bpm,
        key=key,
        lfer=lfer,
        spectral_centroid_hz=spectral_centroid_hz,
        rms_mean=rms_mean,
        top_k=top_k,
    )


class MusaRetrievalService:
    """Wraps a single warm RetrievalEngine for read-only MCP serving."""

    def __init__(self, engine: RetrievalEngine) -> None:
        self.engine = engine

    def catalog_status(self) -> CatalogStatus:
        """Report loaded catalog membership, encoder, and descriptor state."""
        candidates = sum(
            1
            for sample in self.engine.dense_index.samples
            if any(m.catalog == self.engine.catalog for m in sample.memberships)
        )
        return CatalogStatus(
            catalog=self.engine.catalog,
            bundle_dir=str(self.engine.bundle.resolve()),
            audio_root=str(self.engine.dense_index.audio_root.resolve()),
            artifact_references=list(self.engine.artifact_references),
            candidate_count=candidates,
            encoder_loaded=self.engine.encoder is not None,
            encoder_verified=bool(self.engine._encoder_verified),
            descriptors_loaded=bool(self.engine.descriptors),
            artifact_failure_count=len(self.engine.artifact_failures),
        )

    def retrieve(
        self,
        query: Query | dict[str, Any],
        *,
        use_bm25: bool = True,
    ) -> McpRetrieveResponse:
        """Execute strict retrieval and attach absolute local WAV paths + effective BPM."""
        validated = (
            Query.model_validate(query.model_dump())
            if isinstance(query, Query)
            else Query.model_validate(query)
        )
        # Protect MCP stdio stdout from any third-party encoder progress chatter.
        with redirect_stdout(sys.stderr):
            response = self.engine.retrieve(validated, use_bm25=use_bm25)

        audio_root = self.engine.dense_index.audio_root.resolve()
        mcp_results: list[McpRankedResult] = []
        for hit in response.results:
            resolved = resolve_path(audio_root, hit.audio_path)
            if not resolved.is_file():
                raise ValueError(f'missing result audio: {hit.audio_path}; check --audio-root')
            eff_bpm, eff_source = preferred_bpm(hit.labels, hit.descriptors)
            mcp_results.append(
                McpRankedResult(
                    sample_id=hit.sample_id,
                    audio_path=hit.audio_path,
                    resolved_audio_path=str(resolved),
                    rank=hit.rank,
                    dense_score=hit.dense_score,
                    bm25_score=hit.bm25_score,
                    fused_score=hit.fused_score,
                    effective_bpm=eff_bpm,
                    effective_bpm_source=eff_source,
                    labels=hit.labels,
                    descriptors=hit.descriptors,
                    observations=list(hit.observations),
                )
            )
        return McpRetrieveResponse(
            catalog=self.engine.catalog,
            query=response.query,
            artifact_references=list(response.artifact_references),
            configuration_reference=response.configuration_reference,
            ranking_score=response.ranking_score,
            candidate_count=response.candidate_count,
            results=mcp_results,
            diagnostics=list(response.diagnostics),
        )
