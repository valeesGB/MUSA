# TASK-061 · Wire MUSA + REAPER MCP workflow and verify end-to-end placement

| Field | Value |
| --- | --- |
| ID | TASK-061 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | todo |
| Created | 2026-11-20 |
| Updated | 2026-11-20 |
| Dependencies | [TASK-059](TASK-059-reaper-mcp-audit.md), [TASK-060](TASK-060-musa-retrieval-mcp.md) |

## Objective

Wire MUSA's retrieval MCP server together with the frozen REAPER MCP server in an MCP client configuration and verify live multi-track WAV placement, BPM/playrate alignment, undo safety, and error handling on macOS REAPER for Milestone 3 of [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md).

## Prerequisites and constraints

- Frozen REAPER MCP selection and contract from [TASK-059](TASK-059-reaper-mcp-audit.md).
- Verified MUSA retrieval MCP server from [TASK-060](TASK-060-musa-retrieval-mcp.md).
- No credentials, user-private tokens, or non-configurable personal paths committed to the repository.
- Live REAPER verification runs locally on macOS against an existing audited FSLD portable bundle.

## Implementation steps

1. Author a portable MCP client configuration template and a concise arrangement workflow/prompt contract connecting the MUSA retrieval MCP and the frozen REAPER MCP (track naming by role, project BPM setup, loop placement coordinates, `D_PLAYRATE` calculation, and undo-safe revision).
2. Execute bounded live macOS REAPER checks using fixed multi-role test requests (such as drums, bass, and keys at a target BPM), verifying track creation, exact WAV path insertion, project BPM and item playrate alignment, and undo reversal via REAPER session readback.
3. Test failure modes explicitly: zero eligible loops from strict constraints, a missing local WAV path, and a disconnected REAPER Lua bridge, confirming explicit errors and zero REAPER project corruption.
4. Record verification evidence, exact commands/versions, and observed limitations in a dated verification note.

## Deliverables

- Portable MCP client configuration template and arrangement workflow/prompt contract.
- Live macOS REAPER verification record with session readback and failure-mode evidence.

## Acceptance criteria

- [ ] Reproducible MCP client configuration and arrangement workflow instructions connect both servers without hardcoded user-private credentials or non-configurable personal paths.
- [ ] Live macOS REAPER verification confirms multi-track WAV insertion, target BPM/playrate alignment, and clean undo reversal on fixed test requests, recorded with session readback evidence.
- [ ] Failure cases (zero eligible loops, missing WAV path, disconnected REAPER Lua bridge) fail explicitly without corrupting the REAPER project.

## Verification evidence

Not started. Record commands, live REAPER session readback outputs, failure-case outcomes, dates, and links to evidence; do not mark acceptance criteria complete without verification.

GitHub issue: [Issue #129](https://github.com/valeesGB/MUSA/issues/129).

## Blockers and next action

- Blockers: Waiting on [TASK-059](TASK-059-reaper-mcp-audit.md) and [TASK-060](TASK-060-musa-retrieval-mcp.md).
- Next action: Wire client configuration and run live macOS REAPER verification after `TASK-059` and `TASK-060` complete.

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Registry: [Task registry](index.md)

## Change history

- 2026-11-20: Created draft task ([Issue #129](https://github.com/valeesGB/MUSA/issues/129)).
