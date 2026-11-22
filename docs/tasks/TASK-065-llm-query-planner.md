# TASK-065 · Implement provider-agnostic OpenAI-compatible LLM query planner

| Field | Value |
| --- | --- |
| ID | TASK-065 |
| Parent roadmap | [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) |
| Status | done |
| Created | 2026-11-22 |
| Updated | 2026-11-22 |
| Dependencies | [TASK-064](TASK-064-arrangement-contracts-and-design.md) |

## Objective

Implement MUSA's provider-agnostic **LLM Query Planner** (`src/musa/planner/`) that decomposes a natural-language user prompt (and optional listen-and-revise feedback) into a validated `ArrangementPlan` for Milestone 2 of [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md).

## Prerequisites and constraints

- Frozen `ArrangementPlan` schema and prompt/repair contract from [TASK-064](TASK-064-arrangement-contracts-and-design.md).
- Use `requests` (already in `pyproject.toml`) for standard OpenAI-compatible `/chat/completions` HTTP calls; do not add heavyweight provider-specific LLM SDK dependencies.
- Read credentials and model settings exclusively from environment variables or CLI arguments (`MUSA_LLM_BASE_URL`, `MUSA_LLM_API_KEY`, `MUSA_LLM_MODEL`); never commit, log, or serialize API keys.
- Never silently relax retrieval constraints; respect `CatalogStatus.descriptors_loaded` and `CatalogStatus.encoder_loaded`.

## Implementation steps

1. Implement `src/musa/planner/backends.py` with `PlannerBackend` protocol, `OpenAICompatibleBackend` (configurable `base_url`, optional `api_key`, `model`, `temperature=0.0`, `timeout_sec`, `response_format`), and deterministic offline `MockPlannerBackend`.
2. Implement `src/musa/planner/prompts.py` with system/user prompt builders for initial decomposition and listen-and-revise updates (instructing the LLM to preserve `frozen=True` untouched tracks and avoid acoustic bounds when `descriptors_loaded=False`).
3. Implement `src/musa/planner/service.py` with `QueryPlanner.plan(...)` and `QueryPlanner.revise(...)`, JSON extraction (including markdown-fenced JSON), bounded validation-repair retries (`max_retries=2`), and explicit `PlannerValidationError` on exhaustion.
4. Add offline unit tests in `tests/test_query_planner.py` covering valid decomposition, markdown-fenced JSON, repair retry recovery, retry exhaustion, revision track freezing, acoustic-bound guard, and API-key redaction in `OpenAICompatibleBackend` (via `unittest.mock`).

## Deliverables

- `src/musa/planner/` (`__init__.py`, `backends.py`, `prompts.py`, `service.py`).
- Offline `pytest` suite `tests/test_query_planner.py`.

## Acceptance criteria

- [x] `OpenAICompatibleBackend` calls standard OpenAI-compatible `/chat/completions` over `requests` without adding heavyweight LLM SDK dependencies and never logs or serializes API keys.
- [x] `QueryPlanner.plan` and `QueryPlanner.revise` enforce `ArrangementPlan` validation with bounded repair retries (max 2), fail explicitly via `PlannerValidationError` on exhaustion, and preserve `frozen=True` untouched tracks during revisions.
- [x] Offline `pytest` suite (`tests/test_query_planner.py`) covers valid plans, markdown-fenced JSON, repair retries, retry exhaustion, revision preservation, acoustic-bound guard, and HTTP redaction without network access.

## Verification evidence

Implemented `src/musa/planner/` (`__init__.py`, `backends.py`, `prompts.py`, `service.py`) and `tests/test_query_planner.py`.

- Verification record: [2026-11-22 LLM query planner verification](../experiments/2026-11-22-llm-query-planner.md) (`5/5` planner tests, `8/8` combined with contracts).
- GitHub issue: [Issue #143](https://github.com/valeesGB/MUSA/issues/143) · [PR #149](https://github.com/valeesGB/MUSA/pull/149) (open for review against `main`, unmerged; issue #143 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Proceed to [TASK-066](TASK-066-lightweight-composition-engine.md) ([Issue #144](https://github.com/valeesGB/MUSA/issues/144)) to implement the lightweight deterministic composition engine.

## Related files and memory

- Parent roadmap: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) ([Tracker #141](https://github.com/valeesGB/MUSA/issues/141))
- GitHub issue: [Issue #143](https://github.com/valeesGB/MUSA/issues/143)
- Prerequisite task: [TASK-064](TASK-064-arrangement-contracts-and-design.md)
- Registry: [Task registry](index.md)

## Change history

- 2026-11-22: Created draft task ([Issue #143](https://github.com/valeesGB/MUSA/issues/143)).
