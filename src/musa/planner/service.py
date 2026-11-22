"""Validated LLM Query Planner service with bounded Pydantic repair retries."""
from __future__ import annotations

import re
from typing import Annotated, Any, Literal

from pydantic import Field, ValidationError

from musa.composition.contracts import ArrangementPlan
from musa.mcp.contracts import CatalogStatus
from musa.retrieval.contracts.models import Contract, Nonblank

from .backends import PlannerBackend
from .prompts import build_initial_messages, build_revision_messages

_FENCE_RE = re.compile(r'^\s*```(?:json)?\s*\n?(.*?)\n?\s*```\s*$', re.DOTALL | re.IGNORECASE)


class PlannerValidationError(ValueError):
    """Raised when the planner exhausts bounded validation-repair retries."""

    def __init__(self, message: str, *, attempts: int, diagnostics: list[str]) -> None:
        super().__init__(message)
        self.attempts = attempts
        self.diagnostics = list(diagnostics)


class PlannerResult(Contract):
    """Validated planner output with execution provenance."""

    schema_version: Literal['1.0.0'] = '1.0.0'
    plan: ArrangementPlan
    attempts: Annotated[int, Field(gt=0)]
    backend: Nonblank
    model: Nonblank
    warnings: list[Nonblank] = Field(default_factory=list)


def extract_json_text(raw: str) -> str:
    """Strip optional markdown code fences around a JSON object response."""
    stripped = raw.strip()
    match = _FENCE_RE.match(stripped)
    if match:
        return match.group(1).strip()
    return stripped


def _enforce_catalog_guards(plan: ArrangementPlan, catalog_status: CatalogStatus | None) -> None:
    if catalog_status is None:
        return
    if not catalog_status.descriptors_loaded:
        for track in plan.tracks:
            bad_fields = [
                field
                for field in ('lfer', 'spectral_centroid_hz', 'rms_mean')
                if getattr(track.query, field) is not None
            ]
            if bad_fields:
                raise ValueError(
                    f'track {track.role!r} emitted acoustic bounds {bad_fields} '
                    f'while catalog descriptors_loaded=False; omit unsupported acoustic bounds'
                )
    if not catalog_status.encoder_loaded:
        for track in plan.tracks:
            if track.query.text is not None:
                raise ValueError(
                    f'track {track.role!r} emitted query.text while catalog encoder_loaded=False; '
                    f'omit query.text when no CLAP encoder is loaded'
                )


def _enforce_revision_freeze(previous_plan: ArrangementPlan, revised_plan: ArrangementPlan) -> None:
    prev_by_role = {t.role: t for t in previous_plan.tracks}
    for track in revised_plan.tracks:
        if track.frozen and track.role in prev_by_role:
            prev_query = prev_by_role[track.role].resolved_query().model_dump(mode='json')
            curr_query = track.resolved_query().model_dump(mode='json')
            if prev_query != curr_query:
                raise ValueError(
                    f'frozen track {track.role!r} modified its query during revision; '
                    f'keep frozen track queries identical or set frozen=false'
                )


class QueryPlanner:
    """Orchestrates LLM prompt decomposition with bounded schema-repair retries."""

    def __init__(self, backend: PlannerBackend, *, max_retries: int = 2) -> None:
        if max_retries < 0:
            raise ValueError('max_retries must be >= 0')
        self.backend = backend
        self.max_retries = int(max_retries)

    def _run_validated(
        self,
        messages: list[dict[str, str]],
        *,
        catalog_status: CatalogStatus | None = None,
        previous_plan: ArrangementPlan | None = None,
    ) -> PlannerResult:
        conversation = [dict(m) for m in messages]
        schema = ArrangementPlan.model_json_schema()
        diagnostics: list[str] = []

        for attempt in range(1, self.max_retries + 2):
            raw_text = self.backend.complete_json(conversation, schema)
            json_text = extract_json_text(raw_text)
            try:
                plan = ArrangementPlan.model_validate_json(json_text)
                _enforce_catalog_guards(plan, catalog_status)
                if previous_plan is not None:
                    _enforce_revision_freeze(previous_plan, plan)
                return PlannerResult(
                    plan=plan,
                    attempts=attempt,
                    backend=self.backend.backend_name,
                    model=self.backend.model_name,
                )
            except (ValidationError, ValueError) as exc:
                err_msg = str(exc)
                diagnostics.append(f'attempt {attempt}: {err_msg}')
                if attempt > self.max_retries:
                    raise PlannerValidationError(
                        f'ArrangementPlan validation failed after {attempt} attempt(s): {err_msg}',
                        attempts=attempt,
                        diagnostics=diagnostics,
                    ) from exc
                conversation.append({'role': 'assistant', 'content': raw_text})
                conversation.append(
                    {
                        'role': 'user',
                        'content': (
                            'Your JSON response failed strict ArrangementPlan validation:\n'
                            f'{err_msg}\n\n'
                            'Fix every error and return ONLY the corrected ArrangementPlan JSON object.'
                        ),
                    }
                )
        raise AssertionError('unreachable')  # pragma: no cover

    def plan(
        self,
        user_prompt: str,
        *,
        catalog_status: CatalogStatus | None = None,
        default_top_k: int = 5,
    ) -> PlannerResult:
        """Decompose a natural-language user prompt into a validated ArrangementPlan."""
        messages = build_initial_messages(
            user_prompt,
            catalog_status=catalog_status,
            default_top_k=default_top_k,
        )
        return self._run_validated(messages, catalog_status=catalog_status)

    def revise(
        self,
        previous_plan: ArrangementPlan,
        revision_prompt: str,
        *,
        session_readback: dict[str, Any] | None = None,
        catalog_status: CatalogStatus | None = None,
        default_top_k: int = 5,
    ) -> PlannerResult:
        """Update an existing ArrangementPlan from listen-and-revise feedback."""
        messages = build_revision_messages(
            previous_plan,
            revision_prompt,
            session_readback=session_readback,
            catalog_status=catalog_status,
            default_top_k=default_top_k,
        )
        return self._run_validated(
            messages,
            catalog_status=catalog_status,
            previous_plan=previous_plan,
        )
