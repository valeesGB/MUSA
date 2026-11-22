# 2026-11-22 · RM-009 `musa-compose` CLI and `musa_compose_plan` MCP wiring verification

## State

Recorded offline and live `stdio` MCP software verification for
[TASK-067](../tasks/TASK-067-compose-cli-and-mcp-wiring.md) (RM-009 Milestone 4).
Verifies `src/musa/composition/executor.py`, `src/musa/composition/cli.py`,
`musa-compose` CLI entry point, read-only `musa_compose_plan` tool in
`src/musa/mcp/server.py`, and synchronized `configs/reaper_mcp/arrangement-prompt-v1.md`.

## Environment and revision

- **Date:** 2026-11-22
- **Branch:** `issue-145-compose-cli-mcp` (stacked on `issue-144-composition-engine` `0574a06`)
- **Python:** CPython `3.12.12`, `pytest 9.2.0`, `mcp 1.30.0` (isolated `uv run --with 'mcp>=1.0.0,<2.0.0'`)

## Commands executed

```sh
uv run --no-sync pytest tests/test_compose_cli_and_mcp.py tests/test_mcp_server.py \
  tests/test_composition_engine.py tests/test_reaper_arrangement.py \
  tests/test_query_planner.py tests/test_composition_contracts.py -v

uv run --with 'mcp>=1.0.0,<2.0.0' --with pytest --with soundfile \
  --with pydantic --with pandas --with pyarrow --with numpy --with requests \
  pytest tests/test_compose_cli_and_mcp.py tests/test_mcp_server.py -v

uv run --no-sync pytest tests -q
```

## Observed results

- Focused offline + MCP-enabled `stdio` round-trip run (`mcp 1.30.0`): **`7/7` passed** in `21.63 s` (0 skipped), verifying:
  - `musa-compose --dry-run --planner-backend mock` one-shot JSON receipt and `--output-json` export.
  - `musa-compose --dry-run --interactive` REPL (`status`, natural-language revision preserving `frozen=True` drums while updating bass mix to `-5.0 dB`, `quit`).
  - Frozen 18-tool `configs/reaper_mcp/musa-reaper-profile.json` unchanged and `configs/reaper_mcp/arrangement-prompt-v1.md` synchronized with `ArrangementPlan`, `musa_compose_plan`, and `item_set_length`.
  - Live `stdio` subprocess MCP round-trip confirming `['musa_catalog_status', 'musa_compose_plan', 'musa_retrieve']` registration and `musa_retrieve` -> `musa_compose_plan` -> validated `CompositionTimeline`.
- Full repository suite (`tests/` in `.venv`): **`376 passed, 2 skipped, 2 warnings`** in `59.65 s` (the 2 skips are the optional `mcp` `stdio` tests verified above in the `mcp 1.30.0` environment).

## Limits

- Live macOS REAPER 7.84 multitrack execution and 400-loop CLAP + BM25 case study verification belong to [TASK-068](../tasks/TASK-068-e2e-composition-case-study.md).
