# TASK-059 · Audit existing REAPER MCP servers and freeze integration design

| Field | Value |
| --- | --- |
| ID | TASK-059 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | done |
| Created | 2026-11-20 |
| Updated | 2026-11-21 |
| Dependencies | none |

## Objective

Audit candidate open-source Python + Lua-bridge REAPER MCP servers on local macOS REAPER and freeze the selected integration approach (or custom Lua-bridge fallback specification) and MUSA–REAPER interface contract for Milestone 1 of [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md).

## Prerequisites and constraints

- Local macOS REAPER installation available for bounded feasibility checks.
- Do not modify frozen `RM-001`, `RM-005`, or `RM-006` retrieval code or artifacts.
- Exclude `reapy`-based servers (brittle `libpython` dylib linking on macOS) and OSC-only servers (no reliable local WAV insertion or item loop/playrate manipulation), documenting the technical rationale.
- Pin exact upstream repository URL, commit SHA/tag, license, and tool subset before adoption.

## Implementation steps

1. Define a uniform macOS REAPER audit checklist covering installation without `reapy`, Lua bridge startup, track creation/naming, targeted local WAV insertion onto a specific track and bar/time position, loop and BPM time-stretch (`D_PLAYRATE`) support, undo-block safety, license, and tool-list size or filtering.
2. Evaluate at least two candidate Lua-bridge REAPER MCP servers (for example `shiehn/total-reaper-mcp`, `shvaykovski/reaper-daw-mcp-server`, and `TwelveTake-Studios/reaper-mcp`) against the checklist on local macOS REAPER.
3. Apply the RM-008 go/no-go gate: select and pin one passing upstream server (commit SHA, license, minimal tool subset), or document the concrete failure evidence triggering the minimal custom Lua-bridge fallback.
4. Publish the frozen integration architecture, excluded alternatives, and MUSA–REAPER tool contract in `docs/design/reaper-mcp-integration-v1.md` and register it in `docs/design/index.md`.

## Deliverables

- Frozen integration design note `docs/design/reaper-mcp-integration-v1.md` with candidate audit table, exclusion rationale, pinned selection (or fallback spec), and MUSA–REAPER interface contract.
- Updated `docs/design/index.md` and decision entry in `docs/decisions.md`.

## Acceptance criteria

- [x] At least two existing Lua-bridge REAPER MCP servers are audited against the same macOS REAPER checklist (install, track creation, targeted WAV insertion, BPM/playrate alignment, undo, tool count, license).
- [x] `reapy`-based and OSC-only approaches are explicitly recorded as excluded with technical rationale.
- [x] One pinned integration approach (upstream repo + commit SHA + tool subset, or triggered custom-bridge fallback spec) and the MUSA–REAPER interface contract are frozen in `docs/design/reaper-mcp-integration-v1.md`.

## Verification evidence

Audited three Lua-bridge candidates (`xDarkzx/Reaper-MCP` @ `525b62ca`, `TwelveTake-Studios/reaper-mcp` @ `3718e015`, `shiehn/total-reaper-mcp` @ `5e87d523`) plus reference `reapy` (`bonfire-systems/reaper-mcp` @ `e3dff9fd`) and OSC (`sandraschi/reaper-mcp` @ `3cb539ed`) servers. Ran isolated `uv` Python 3.12 installs and live macOS Apple Silicon REAPER 7.84 sandbox checks on both `xDarkzx/Reaper-MCP` and `TwelveTake-Studios/reaper-mcp`.

- Live REAPER 7.84 evidence and exact measurements: [2026-11-21 REAPER MCP audit](../experiments/2026-11-21-reaper-mcp-audit.md).
- Frozen selection (`xDarkzx/Reaper-MCP` v0.8.3 / `525b62cab7b31f57920bd904f4c4b85627ff0aa2`, Apache-2.0, 18-tool `musa-v1` allowlist profile) and MUSA–REAPER interface contract: [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md).
- GitHub issue: [Issue #127](https://github.com/valeesGB/MUSA/issues/127) · [PR #133](https://github.com/valeesGB/MUSA/pull/133) (open for review against `main`, unmerged; issue #127 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Proceed to [TASK-060](TASK-060-musa-retrieval-mcp.md) ([Issue #128](https://github.com/valeesGB/MUSA/issues/128)) to implement the read-only MUSA retrieval MCP server wrapper.

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Frozen design: [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md)
- Verification record: [2026-11-21 REAPER MCP audit](../experiments/2026-11-21-reaper-mcp-audit.md)
- Registry: [Task registry](index.md)
- Retrieval interface reference: [Engine and CLI design](../design/engine-cli-v1.md)

## Change history

- 2026-11-20: Created draft task ([Issue #127](https://github.com/valeesGB/MUSA/issues/127)).
- 2026-11-21: Completed macOS REAPER 7.84 audit and froze `xDarkzx/Reaper-MCP` (`525b62ca`) + `musa-v1` profile in `docs/design/reaper-mcp-integration-v1.md`.
- 2026-11-22: Tightened frozen `musa-v1` allowlist from 22 to 18 tools (dropped `project_new` due to blocking action `40023` save dialog, plus redundant `project_undo_group`, `item_insert_media`, and `track_create`).
