# TASK-067 · Wire musa-compose CLI, interactive revision loop, and MCP helper

| Field | Value |
| --- | --- |
| ID | TASK-067 |
| Parent roadmap | [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) |
| Status | done |
| Created | 2026-11-22 |
| Updated | 2026-11-22 |
| Dependencies | [TASK-065](TASK-065-llm-query-planner.md), [TASK-066](TASK-066-lightweight-composition-engine.md) |

## Objective

Wire the end-to-end orchestration layer via the `musa-compose` CLI (one-shot, `--dry-run`, mock-planner, and `--interactive` listen-and-revise modes), add the read-only `musa_compose_plan` helper tool to `musa-mcp`, and synchronize `configs/reaper_mcp/arrangement-prompt-v1.md` for Milestone 4 of [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md).

## Prerequisites and constraints

- Completed LLM Query Planner ([TASK-065](TASK-065-llm-query-planner.md)) and Lightweight Composition Engine ([TASK-066](TASK-066-lightweight-composition-engine.md)).
- Preserve frozen `musa_catalog_status` and `musa_retrieve` contracts in `src/musa/mcp/server.py`, frozen 18-tool `configs/reaper_mcp/musa-reaper-profile.json`, and existing `musa-retrieve` / `musa-mcp` behavior.
- Keep stdout clean for MCP `stdio` framing in `musa-mcp`.

## Implementation steps

1. Implement `src/musa/composition/executor.py` orchestrating `QueryPlanner` -> `musa-mcp` (or local `MusaRetrievalService` in `--dry-run`) -> `compose_timeline` -> `xDarkzx/Reaper-MCP` (`load_loops`, `item_duplicate`, `item_set_length`, `track_set_volume`, `track_set_pan`, readback, and targeted revision swap keeping frozen tracks untouched).
2. Implement `src/musa/composition/cli.py` and register `musa-compose = "musa.composition.cli:main"` in `pyproject.toml`, supporting one-shot, `--dry-run`, `--planner-backend mock`, and `--interactive` listen-and-revise commands (revise, undo, quit).
3. Add read-only `musa_compose_plan` tool to `src/musa/mcp/server.py` and update `configs/reaper_mcp/arrangement-prompt-v1.md` to reference `ArrangementPlan` and `musa_compose_plan`.
4. Add offline `pytest` suite `tests/test_compose_cli_and_mcp.py` testing CLI dry-run, revision flow, and live `stdio` `musa_compose_plan` round-trip.

## Deliverables

- `src/musa/composition/executor.py`, `src/musa/composition/cli.py`, and `musa-compose` entry point in `pyproject.toml`.
- Read-only `musa_compose_plan` tool in `src/musa/mcp/server.py` and updated `configs/reaper_mcp/arrangement-prompt-v1.md`.
- Offline `pytest` suite `tests/test_compose_cli_and_mcp.py`.

## Acceptance criteria

- [x] `musa-compose` runs end-to-end in `--dry-run` and mock-planner modes offline and supports `--interactive` listen-and-revise commands (targeted track revision, undo, quit) over dual-MCP `stdio`.
- [x] `musa-mcp` exposes read-only `musa_compose_plan` without altering frozen `musa_catalog_status` or `musa_retrieve` contracts, and `configs/reaper_mcp/arrangement-prompt-v1.md` is synchronized.
- [x] Offline `pytest` suite (`tests/test_compose_cli_and_mcp.py`) covers CLI dry-run, revision flow, and live `stdio` `musa_compose_plan` round-trip; full repository test suite remains green.

## Verification evidence

Implemented `src/musa/composition/executor.py`, `src/musa/composition/cli.py`, registered `musa-compose` in `pyproject.toml`, added read-only `musa_compose_plan` to `src/musa/mcp/server.py`, synchronized `configs/reaper_mcp/arrangement-prompt-v1.md`, and added `tests/test_compose_cli_and_mcp.py`.

- Verification record: [2026-11-22 Compose CLI and MCP wiring verification](../experiments/2026-11-22-compose-cli-mcp.md).
- GitHub issue: [Issue #145](https://github.com/valeesGB/MUSA/issues/145) · [PR #151](https://github.com/valeesGB/MUSA/pull/151) (open for review against `main`, unmerged; issue #145 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Proceed to [TASK-068](TASK-068-e2e-composition-case-study.md) ([Issue #146](https://github.com/valeesGB/MUSA/issues/146)) to run the live single-prompt composition case study against the 400-loop FSLD CLAP proxy bundle and macOS REAPER 7.84.

## Related files and memory

- Parent roadmap: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) ([Tracker #141](https://github.com/valeesGB/MUSA/issues/141))
- GitHub issue: [Issue #145](https://github.com/valeesGB/MUSA/issues/145)
- Prerequisite tasks: [TASK-065](TASK-065-llm-query-planner.md), [TASK-066](TASK-066-lightweight-composition-engine.md)
- Existing MCP server & prompt: `src/musa/mcp/server.py`, `configs/reaper_mcp/arrangement-prompt-v1.md`
- Registry: [Task registry](index.md)

## Change history

- 2026-11-22: Created draft task ([Issue #145](https://github.com/valeesGB/MUSA/issues/145)).
