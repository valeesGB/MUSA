# TASK-066 · Implement lightweight deterministic composition engine

| Field | Value |
| --- | --- |
| ID | TASK-066 |
| Parent roadmap | [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) |
| Status | done |
| Created | 2026-11-22 |
| Updated | 2026-11-22 |
| Dependencies | [TASK-064](TASK-064-arrangement-contracts-and-design.md) |

## Objective

Implement the lightweight deterministic **Composition Engine** (`src/musa/composition/engine.py`) and bridge helper in `src/musa/mcp/arrangement.py` for Milestone 3 of [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md).

## Prerequisites and constraints

- Frozen `ArrangementPlan` / `CompositionTimeline` contracts and scoring/tiling rules from [TASK-064](TASK-064-arrangement-contracts-and-design.md).
- Keep the engine lightweight and descriptor-optional (no chroma harmonic or LFER/centroid cross-track ensemble scoring).
- Reuse `bars_to_seconds` and `ReaperLoopEntry` from `src/musa/mcp/` without breaking `build_load_loops_plan` or existing `tests/test_reaper_arrangement.py`.
- Preserve strict zero-result / missing-WAV error reporting without fabricating placeholder audio or relaxing constraints.

## Implementation steps

1. Implement WAV header duration probing (`probe_wav_duration_sec` via `soundfile.info` with stdlib `wave` fallback) and half/1x/2x playrate computation (`compute_effective_playrate`) matching `xDarkzx/Reaper-MCP`'s `load_loops`.
2. Implement deterministic candidate selection (`select_candidate`) supporting `playrate_aware` (`1 / (1 + rank_weight * (rank - 1)) - lambda_rate * |log2(playrate)|`) and `top1` modes with canonical `(rank, sample_id)` tie-breaking.
3. Implement `compose_timeline` computing multi-section bar offsets (`position_sec`), `duplicate_count` for short loops, `trim_length_sec` for loops exceeding section length, default role mix levels (`drums`, `bass`, `keys`, `lead`) with planner overrides, and structured `CompositionError` accounting.
4. Add `timeline_to_load_loops_payload` to `src/musa/mcp/arrangement.py` and write comprehensive offline `pytest` tests in `tests/test_composition_engine.py`.

## Deliverables

- `src/musa/composition/engine.py`.
- Backwards-compatible `timeline_to_load_loops_payload` helper in `src/musa/mcp/arrangement.py`.
- Offline `pytest` suite `tests/test_composition_engine.py`.

## Acceptance criteria

- [x] `compose_timeline` deterministically produces `CompositionTimeline` with playrate-distortion-aware candidate selection, bar-grid offsets/tiling/trimming, and default role mix levels while preserving `top1` mode and canonical tie-breaks.
- [x] Missing role responses, zero eligible loops, and missing WAV files record structured `CompositionError` entries without fabricating loop placements or relaxing retrieval constraints.
- [x] `src/musa/mcp/arrangement.py` exposes `timeline_to_load_loops_payload` without breaking `build_load_loops_plan`; offline `pytest` suite (`tests/test_composition_engine.py`) and existing tests pass.

## Verification evidence

Implemented `src/musa/composition/engine.py`, exported helpers in `src/musa/composition/__init__.py`, added `timeline_to_load_loops_payload` to `src/musa/mcp/arrangement.py`, and added `tests/test_composition_engine.py`.

- Verification record: [2026-11-22 Composition engine verification](../experiments/2026-11-22-composition-engine.md) (`4/4` new engine tests, `14/14` combined with `test_reaper_arrangement.py`, `test_composition_contracts.py`, and `test_query_planner.py`).
- GitHub issue: [Issue #144](https://github.com/valeesGB/MUSA/issues/144) · [PR #150](https://github.com/valeesGB/MUSA/pull/150) (open for review against `main`, unmerged; issue #144 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Proceed to [TASK-067](TASK-067-compose-cli-and-mcp-wiring.md) ([Issue #145](https://github.com/valeesGB/MUSA/issues/145)) to wire `musa-compose` CLI, interactive listen-and-revise loop, and `musa_compose_plan` MCP helper.

## Related files and memory

- Parent roadmap: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) ([Tracker #141](https://github.com/valeesGB/MUSA/issues/141))
- GitHub issue: [Issue #144](https://github.com/valeesGB/MUSA/issues/144)
- Prerequisite task: [TASK-064](TASK-064-arrangement-contracts-and-design.md)
- Existing MCP arrangement helper: `src/musa/mcp/arrangement.py`
- Registry: [Task registry](index.md)

## Change history

- 2026-11-22: Created draft task ([Issue #144](https://github.com/valeesGB/MUSA/issues/144)).
