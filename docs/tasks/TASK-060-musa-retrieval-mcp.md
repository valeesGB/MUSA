# TASK-060 · Implement MUSA retrieval MCP server wrapper

| Field | Value |
| --- | --- |
| ID | TASK-060 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | todo |
| Created | 2026-11-20 |
| Updated | 2026-11-20 |
| Dependencies | [TASK-059](TASK-059-reaper-mcp-audit.md) |

## Objective

Implement a minimal, read-only Python MCP server exposing MUSA's verified `musa.retrieval.RetrievalEngine` over `stdio` for Milestone 2 of [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md).

## Prerequisites and constraints

- Frozen MUSA–REAPER interface contract from [TASK-059](TASK-059-reaper-mcp-audit.md) (`docs/design/reaper-mcp-integration-v1.md`).
- Reuse `musa.retrieval.RetrievalEngine`, `Query`, and `Response` directly without altering frozen `RM-001` retrieval semantics, ranking behavior, or CLI exit/output behavior.
- Isolate any MCP SDK dependency in an optional dependency group in `pyproject.toml` managed with `uv` so existing audio/CLAP lockfiles remain intact.
- Keep all MCP protocol traffic clean on `stdout` (redirect third-party CLAP logs to `stderr`, matching `musa.retrieval.cli`).

## Implementation steps

1. Add an optional MCP dependency group and a read-only `stdio` server module (e.g., `src/musa/mcp/`) with a CLI entry point.
2. Initialize and reuse one `RetrievalEngine` (and optional `ClapEncoder`) per server process, validating query inputs with `Query` and returning validated `Response` payloads plus resolved absolute local WAV paths and tempo/key/role metadata.
3. Preserve strict constraint filtering, impossible-query zero-result diagnostics, and explicit structured errors on invalid inputs or missing audio files without relaxing constraints.
4. Add offline `pytest` unit and MCP-protocol tests using fixture bundles so the server is verified without requiring a running REAPER instance.

## Deliverables

- Read-only MUSA retrieval MCP server implementation and optional dependency wiring.
- Offline `pytest` test suite covering tool schemas, strict retrieval, diagnostics, and error handling.

## Acceptance criteria

- [ ] The MCP server exposes structured retrieval tools backed directly by `musa.retrieval.RetrievalEngine` without modifying frozen retrieval semantics or existing CLI behavior.
- [ ] Invalid queries, missing audio files, and zero-result constrained queries return explicit structured errors or empty diagnostics without constraint relaxation.
- [ ] Offline `pytest` unit and MCP-protocol tests pass without requiring a running REAPER instance, and existing repository tests remain green.

## Verification evidence

Not started. Record commands, test counts, outcomes, dates, and links to evidence; do not mark acceptance criteria complete without verification.

GitHub issue: [Issue #128](https://github.com/valeesGB/MUSA/issues/128).

## Blockers and next action

- Blockers: Waiting on [TASK-059](TASK-059-reaper-mcp-audit.md) to freeze the interface contract.
- Next action: Implement the read-only MCP wrapper after `TASK-059` completes.

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Registry: [Task registry](index.md)
- Existing retrieval engine: [Engine and CLI design](../design/engine-cli-v1.md)

## Change history

- 2026-11-20: Created draft task ([Issue #128](https://github.com/valeesGB/MUSA/issues/128)).
