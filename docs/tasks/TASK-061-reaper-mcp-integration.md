# TASK-061 · Wire MUSA + REAPER MCP workflow and verify end-to-end placement

| Field | Value |
| --- | --- |
| ID | TASK-061 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | done |
| Created | 2026-11-20 |
| Updated | 2026-11-22 |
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

- [x] Reproducible MCP client configuration and arrangement workflow instructions connect both servers without hardcoded user-private credentials or non-configurable personal paths.
- [x] Live macOS REAPER verification confirms multi-track WAV insertion, target BPM/playrate alignment, and clean undo reversal on fixed test requests, recorded with session readback evidence.
- [x] Failure cases (zero eligible loops, missing WAV path, disconnected REAPER Lua bridge) fail explicitly without corrupting the REAPER project.

## Verification evidence

Added `configs/reaper_mcp/` (`musa-reaper-profile.json`, `mcp-client-config.template.json`, `arrangement-prompt-v1.md`), `src/musa/mcp/arrangement.py`, `scripts/verify_reaper_mcp_e2e.py`, and `tests/test_reaper_arrangement.py`.

- Live macOS REAPER 7.84 dual-MCP verification (3 real FSLD WAVs, `125 -> 120 BPM` `playrate=0.96` alignment, single-step & 6-step batch undo reversal, and all three failure cases): [2026-11-21 Dual-MCP REAPER integration verification](../experiments/2026-11-21-reaper-mcp-integration.md).
- GitHub issue: [Issue #129](https://github.com/valeesGB/MUSA/issues/129) · [PR #137](https://github.com/valeesGB/MUSA/pull/137) (open for review against `main`, unmerged; issue #129 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Execute [TASK-062](TASK-062-reaper-case-study.md) ([Issue #130](https://github.com/valeesGB/MUSA/issues/130)) for the qualitative thesis case study and reproduction guide.

## Follow-up integration memo (LLM prompt decomposition)

- **Required linkage when implementing prompt splitting:** `TASK-061` currently verifies multi-role handoff from pre-split per-role requests (or manual MCP host orchestration via `configs/reaper_mcp/arrangement-prompt-v1.md`). When MUSA implements the LLM component that divides a single natural-language user prompt into per-role queries and bar layout, wire its output directly into `musa_retrieve` -> `src/musa/mcp/arrangement.py` (`build_load_loops_plan`, `bars_to_seconds`) -> REAPER `load_loops` and synchronize `configs/reaper_mcp/arrangement-prompt-v1.md`. See [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md#planned-future-integration-llm-prompt-decomposition-layer---task-061-arrangement-handoff).

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Integration design & future prompt-decomposition memo: [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md)
- Verification record: [2026-11-21 Dual-MCP REAPER integration verification](../experiments/2026-11-21-reaper-mcp-integration.md)
- Registry: [Task registry](index.md)

## Change history

- 2026-11-20: Created draft task ([Issue #129](https://github.com/valeesGB/MUSA/issues/129)).
- 2026-11-21: Added portable dual-MCP configs, arrangement planner, offline tests, and live macOS REAPER 7.84 end-to-end verification.
- 2026-11-22: Recorded follow-up integration memo linking the planned LLM user-prompt decomposition layer into `TASK-061`'s `musa_retrieve` -> `build_load_loops_plan` -> REAPER handoff.
