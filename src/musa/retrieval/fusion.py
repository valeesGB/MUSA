"""Strict eligibility followed by complete exact ranks and equal-weight RRF."""
from dataclasses import dataclass
from .contracts import Query
from .filters import FilterCandidate, FilterOutcome, filter_candidates
from .lexical import BM25Index

RRF_K = 60


@dataclass(frozen=True)
class HybridHit:
    candidate: FilterCandidate
    dense_score: float | None = None
    bm25_score: float | None = None
    fused_score: float | None = None
    dense_rank: int | None = None
    bm25_rank: int | None = None

    @property
    def sample_id(self):
        return self.candidate.sample_id


@dataclass(frozen=True)
class HybridOutcome:
    filters: FilterOutcome
    hits: tuple[HybridHit, ...]


def rank_hybrid(query, dense_index, *, catalog='proxy', descriptors=(),
                query_vector=None, use_bm25=True):
    """Return ALL eligible rows. Caller applies top_k only after this operation.

    A text query requires its encoded unit vector. Text-free queries bypass both
    branches. Unavailable eligible embeddings are an explicit error, never pruning.
    """
    query = Query.model_validate(query.model_dump())
    outcome = filter_candidates(query, dense_index.samples, catalog=catalog,
                                descriptors=descriptors)
    candidates = {c.sample_id: c for c in outcome.eligible}
    if not query.text:
        return HybridOutcome(outcome, tuple(HybridHit(c) for c in outcome.eligible))
    if not candidates:
        return HybridOutcome(outcome, ())
    if query_vector is None:
        raise ValueError('text query requires query_vector')
    dense = dense_index.search(query_vector, top_k=len(candidates), candidate_ids=tuple(candidates))
    if len(dense) != len(candidates) or {h.sample_id for h in dense} != set(candidates):
        raise ValueError('dense ranking must cover every eligible candidate exactly once')
    # Canonical ties are imposed again at the fusion boundary.
    dense = sorted(dense, key=lambda h: (-h.score, h.sample_id))
    dr = {h.sample_id: (rank, h.score) for rank, h in enumerate(dense, 1)}
    lexical = BM25Index(dense_index.samples, catalog=catalog).search(query.text, candidate_ids=tuple(candidates)) if use_bm25 else ()
    lr = {h.sample_id: (rank, h.score) for rank, h in enumerate(lexical, 1)}
    hits = []
    for sid, candidate in candidates.items():
        rank, score = dr[sid]
        lexical_rank, lexical_score = lr.get(sid, (None, None))
        fused = 1 / (RRF_K + rank) + 1 / (RRF_K + lexical_rank) if use_bm25 else None
        hits.append(HybridHit(candidate, score, lexical_score, fused, rank, lexical_rank))
    return HybridOutcome(outcome, tuple(sorted(hits, key=lambda h: (
        -(h.fused_score if use_bm25 else h.dense_score), h.sample_id))))
