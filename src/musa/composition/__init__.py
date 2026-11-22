"""Lightweight deterministic composition contracts and scheduling engine."""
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

__all__ = [
    'ArrangementPlan',
    'ClipPlacementOp',
    'CompositionError',
    'CompositionTimeline',
    'DEFAULT_ROLE_MIX',
    'SectionSpec',
    'TrackMixOp',
    'TrackQuerySpec',
    'compose_timeline',
    'compute_effective_playrate',
    'probe_wav_duration_sec',
    'score_candidate',
    'select_candidate',
]
