# TASK-059 · Audit existing REAPER MCP servers and freeze integration design

| Field | Value |
| --- | --- |
| ID | TASK-059 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | todo |
| Created | 2026-11-20 |
| Updated | 2026-11-20 |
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

- [ ] At least two existing Lua-bridge REAPER MCP servers are audited against the same macOS REAPER checklist (install, track creation, targeted WAV insertion, BPM/playrate alignment, undo, tool count, license).
- [ ] `reapy`-based and OSC-only approaches are explicitly recorded as excluded with technical rationale.
- [ ] One pinned integration approach (upstream repo + commit SHA + tool subset, or triggered custom-bridge fallback spec) and the MUSA–REAPER interface contract are frozen in `docs/design/reaper-mcp-integration-v1.md`.

## Verification evidence

Not started. Record commands, audited commit SHAs, macOS REAPER check outcomes, dates, and links to evidence; do not mark acceptance criteria complete without verification.

GitHub issue: [Issue #127](https://github.com/valeesGB/MUSA/issues/127).

## Blockers and next action

- Blockers: None for planning; execution requires local macOS REAPER access.
- Next action: Begin candidate audit once RM-008 execution is authorized.

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Registry: [Task registry](index.md)
- Retrieval interface reference: [Engine and CLI design](../design/engine-cli-v1.md)

## Change history

- 2026-11-20: Created draft task ([Issue #127](https://github.com/valeesGB/MUSA/issues/127)).
