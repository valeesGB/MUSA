"""Lightweight deterministic composition contracts, scheduling engine, and orchestrator."""
from .contracts import (
    ArrangementPlan,
    ClipPlacementOp,
    CompositionError,
    CompositionTimeline,
    SectionSpec,
    TrackMixOp,
    TrackQuerySpec,
)
from .engine import (
    DEFAULT_ROLE_MIX,
    compose_timeline,
    compute_effective_playrate,
    probe_wav_duration_sec,
    score_candidate,
    select_candidate,
)
from .executor import (
    CompositionOrchestrator,
    CompositionSessionState,
    query_to_mcp_args,
)

__all__ = [
    'ArrangementPlan',
    'ClipPlacementOp',
    'CompositionError',
    'CompositionOrchestrator',
    'CompositionSessionState',
    'CompositionTimeline',
    'DEFAULT_ROLE_MIX',
    'SectionSpec',
    'TrackMixOp',
    'TrackQuerySpec',
    'compose_timeline',
    'compute_effective_playrate',
    'probe_wav_duration_sec',
    'query_to_mcp_args',
    'score_candidate',
    'select_candidate',
]
