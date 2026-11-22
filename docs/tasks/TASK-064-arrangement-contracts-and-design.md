# TASK-064 · Freeze ArrangementPlan and CompositionTimeline contracts and design

| Field | Value |
| --- | --- |
| ID | TASK-064 |
| Parent roadmap | [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) |
| Status | done |
| Created | 2026-11-22 |
| Updated | 2026-11-22 |
| Dependencies | none |

## Objective

Freeze the versioned Pydantic v2 contracts (`ArrangementPlan`, `SectionSpec`, `TrackQuerySpec`, `CompositionTimeline`, `ClipPlacementOp`, `TrackMixOp`, `CompositionError`) in `src/musa/composition/contracts.py` and publish the technical specification `docs/design/query-planner-composition-v1.md` for Milestone 1 of [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md).

## Prerequisites and constraints

- Link directly into [TASK-061](TASK-061-reaper-mcp-integration.md)'s `musa_retrieve` -> `src/musa/mcp/arrangement.py` (`build_load_loops_plan`, `bars_to_seconds`) -> REAPER `load_loops` handoff per the 2026-11-22 integration memo in [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md).
- Reuse `musa.retrieval.contracts.models` (`Contract`, `Query`, `Role`, `Key`, `SampleID`, `Positive`, `Number`, `Count`, `Nonblank`) and `musa.mcp.contracts.ReaperLoopEntry` directly without modifying frozen `RM-001` or `RM-008` contracts.
- Keep all models strict (`extra='forbid'`, `strict=True`, `allow_inf_nan=False`).

## Implementation steps

1. Write `docs/design/query-planner-composition-v1.md` specifying the `ArrangementPlan` and `CompositionTimeline` JSON schemas, LLM planner prompt/repair rules, `descriptors_loaded=False` acoustic guard, playrate-aware selection formula, bar-grid tiling/trimming rules, default role mix table, and `TASK-061` handoff linkage; register it in `docs/design/index.md`.
2. Implement `src/musa/composition/__init__.py` and `src/musa/composition/contracts.py` with full cross-field validators (section range ordering, unique `active_roles`, track-to-query role consistency, section-role coverage in `ArrangementPlan.tracks`).
3. Add offline unit tests in `tests/test_composition_contracts.py` covering valid serialization/deserialization, strict rejection of extra/invalid fields, key normalization reuse, and role/section consistency checks.

## Deliverables

- Frozen design specification `docs/design/query-planner-composition-v1.md` (registered in `docs/design/index.md`).
- Strict Pydantic v2 contracts in `src/musa/composition/contracts.py`.
- Offline `pytest` test suite `tests/test_composition_contracts.py`.

## Acceptance criteria

- [x] `docs/design/query-planner-composition-v1.md` freezes schemas, planner prompt/repair rules, playrate-aware selection formula, bar-grid tiling rules, default role mix table, and `TASK-061` handoff linkage, registered in `docs/design/index.md`.
- [x] `src/musa/composition/contracts.py` implements strict Pydantic v2 models (`extra='forbid'`, `strict=True`, `allow_inf_nan=False`) reusing `musa.retrieval.contracts.models.Query` and `musa.mcp.contracts.ReaperLoopEntry`.
- [x] Offline `pytest` suite (`tests/test_composition_contracts.py`) passes and existing repository tests remain green.

## Verification evidence

Implemented `docs/design/query-planner-composition-v1.md` (registered in `docs/design/index.md`), `src/musa/composition/__init__.py`, `src/musa/composition/contracts.py`, and `tests/test_composition_contracts.py`.

- Verification record: [2026-11-22 Composition contracts verification](../experiments/2026-11-22-composition-contracts.md).
- GitHub issue: [Issue #142](https://github.com/valeesGB/MUSA/issues/142) · [PR #148](https://github.com/valeesGB/MUSA/pull/148) (open for review against `main`, unmerged; issue #142 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Proceed to [TASK-065](TASK-065-llm-query-planner.md) ([Issue #143](https://github.com/valeesGB/MUSA/issues/143)) and [TASK-066](TASK-066-lightweight-composition-engine.md) ([Issue #144](https://github.com/valeesGB/MUSA/issues/144)).

## Related files and memory

- Parent roadmap: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) ([Tracker #141](https://github.com/valeesGB/MUSA/issues/141))
- GitHub issue: [Issue #142](https://github.com/valeesGB/MUSA/issues/142)
- Upstream handoff design: [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md)
- Existing retrieval contracts: [Retrieval contracts v1](../design/retrieval-contracts-v1.md)
- Registry: [Task registry](index.md)

## Change history

- 2026-11-22: Created draft task ([Issue #142](https://github.com/valeesGB/MUSA/issues/142)).
