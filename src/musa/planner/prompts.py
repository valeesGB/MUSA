"""System and user prompt builders for MUSA's LLM Query Planner."""
from __future__ import annotations

import json
from typing import Any

from musa.composition.contracts import ArrangementPlan
from musa.mcp.contracts import CatalogStatus

_SYSTEM_CORE = """You are MUSA's Query Planner for assisted music production.
Your sole job is to decompose a user's natural-language music arrangement request into a
single strictly valid JSON object matching the MUSA ArrangementPlan v1.0.0 schema.

Hard rules (violating any rule causes rejection):
1. Return ONLY a raw JSON object (no surrounding prose, no extra keys).
2. Allowed roles are strictly: "bass", "drums", "keys", "lead".
3. Every section has zero-based integer bar bounds [start_bar, end_bar) with
   0 <= start_bar < end_bar <= total_bars, unique active_roles, and no overlapping
   bar spans for the same role across sections.
4. Every role referenced in any section.active_roles MUST appear once in tracks.
5. Each track.query must satisfy MUSA's frozen Query v1.0.0 schema:
   - schema_version: "1.0.0", language: "en"
   - role: matches track.role
   - bpm: {"target": <positive float>, "tolerance": 0.04, "half_double": false} (optional)
   - key: exact normalized tonic with optional # or b and optional minor m
     (examples: "C", "F#", "Bb", "Am", "C#m"; omit if unspecified; usually omit on drums)
   - text: concise English musical/timbral description (when encoder is loaded)
   - top_k: positive integer (recommended default: %d)
6. Never fabricate audio file paths or sample IDs. Never silently drop requested constraints.
"""


def _catalog_guidance(catalog_status: CatalogStatus | None) -> str:
    if catalog_status is None:
        return (
            'Catalog status not supplied: keep queries clean and conservative; avoid acoustic '
            'bounds (lfer, spectral_centroid_hz, rms_mean) unless explicitly requested.'
        )
    lines = [
        f'Active catalog: {catalog_status.catalog} ({catalog_status.candidate_count} candidates).',
    ]
    if catalog_status.encoder_loaded:
        lines.append(
            'CLAP text encoder is LOADED: provide concise English text descriptions in '
            'each track.query.text for CLAP + BM25 hybrid retrieval.'
        )
    else:
        lines.append(
            'CLAP text encoder is NOT loaded: omit query.text (set text=null or omit it) '
            'and use structured musical constraints only (role, bpm, key).'
        )
    if catalog_status.descriptors_loaded:
        lines.append(
            'Acoustic descriptors are LOADED: you may include lfer, spectral_centroid_hz, '
            'or rms_mean bounds when the user explicitly requests spectral/dynamic qualities.'
        )
    else:
        lines.append(
            'Acoustic descriptors are NOT loaded: DO NOT emit lfer, spectral_centroid_hz, '
            'or rms_mean bounds in any track.query (omit them completely).'
        )
    return '\n'.join(lines)


def build_initial_messages(
    user_prompt: str,
    *,
    catalog_status: CatalogStatus | None = None,
    default_top_k: int = 5,
) -> list[dict[str, str]]:
    """Build system + user messages for initial natural-language arrangement planning."""
    if not user_prompt or not user_prompt.strip():
        raise ValueError('user_prompt must be non-blank')
    schema_hint = json.dumps(ArrangementPlan.model_json_schema(), indent=2)
    system = (
        (_SYSTEM_CORE % int(default_top_k))
        + '\nCatalog capabilities:\n'
        + _catalog_guidance(catalog_status)
        + '\nJSON Schema:\n'
        + schema_hint
    )
    user = (
        f'User arrangement request:\n{user_prompt.strip()}\n\n'
        f'Set "user_prompt" to the exact request above and return only valid ArrangementPlan JSON.'
    )
    return [
        {'role': 'system', 'content': system},
        {'role': 'user', 'content': user},
    ]


def build_revision_messages(
    previous_plan: ArrangementPlan,
    revision_prompt: str,
    *,
    session_readback: dict[str, Any] | None = None,
    catalog_status: CatalogStatus | None = None,
    default_top_k: int = 5,
) -> list[dict[str, str]]:
    """Build messages for iterative listen-and-revise updates preserving frozen tracks."""
    if not revision_prompt or not revision_prompt.strip():
        raise ValueError('revision_prompt must be non-blank')
    system = (
        (_SYSTEM_CORE % int(default_top_k))
        + '\nRevision rules:\n'
        + '7. Keep every untouched track with "frozen": true and its EXACT previous query.\n'
        + '8. Set "frozen": false ONLY on tracks the user asked to swap, re-query, or modify.\n'
        + '9. Preserve project_bpm, beats_per_bar, key, and sections unless the revision explicitly changes them.\n'
        + '\nCatalog capabilities:\n'
        + _catalog_guidance(catalog_status)
    )
    payload: dict[str, Any] = {
        'previous_plan': previous_plan.model_dump(mode='json'),
        'revision_request': revision_prompt.strip(),
    }
    if session_readback is not None:
        payload['reaper_session_readback'] = session_readback
    user = (
        'Revise the existing arrangement plan according to the user feedback.\n'
        + json.dumps(payload, indent=2, allow_nan=False)
        + '\nReturn only the updated ArrangementPlan JSON object.'
    )
    return [
        {'role': 'system', 'content': system},
        {'role': 'user', 'content': user},
    ]
