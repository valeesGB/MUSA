# 2026-11-21 · MUSA retrieval MCP server wrapper verification

## State

Recorded software verification for [TASK-060](../tasks/TASK-060-musa-retrieval-mcp.md)
(RM-008 Milestone 2). Verifies the read-only `musa-mcp` stdio server, Pydantic
contracts, warm encoder reuse, strict constraint diagnostics, error handling,
and full repository test compatibility offline without REAPER running.

## Environment and revision

- **Date:** 2026-11-21
- **Branch base:** `issue-127-reaper-mcp-audit` (`84899f2`)
- **Host OS / Arch:** macOS (Apple Silicon `arm64`)
- **Python / packaging:** `uv` with CPython `3.13.9` (synced via `uv.lock`, `uv lock --check --offline` passed) and optional extra `.[dev,audio,web,mcp]` (`mcp==1.30.0`, pinned `<2.0.0`)

## Implementation verified

- `pyproject.toml`: added optional `mcp = ["mcp>=1.0.0,<2.0.0"]` dependency group and `musa-mcp = "musa.mcp.server:main"` script entry point.
- `src/musa/mcp/contracts.py`: strict Pydantic v2 models (`CatalogStatus`, `McpRankedResult`, `McpRetrieveResponse`, `ReaperLoopEntry`) built on frozen `musa.retrieval.contracts`.
- `src/musa/mcp/service.py`: `MusaRetrievalService` wrapping one warm `RetrievalEngine` instance, resolving absolute local WAV paths via `resolve_path`, computing effective BPM via `preferred_bpm` (`annotated` before `estimated`), and preserving strict constraint filtering without relaxation.
- `src/musa/mcp/server.py`: `FastMCP` read-only `stdio` server exposing `musa_catalog_status` and `musa_retrieve`, redirecting third-party stdout noise to `sys.stderr`.
- `tests/test_mcp_server.py`: offline unit and real `stdio` subprocess MCP protocol tests.

## Commands and observations

1. **Focused MCP test suite (`pytest tests/test_mcp_server.py -v`):**
   - `4 passed`:
     - `test_catalog_status_and_service_retrieval`: verified `CatalogStatus`, annotated-before-estimated BPM precedence, absolute `resolved_audio_path`, `to_reaper_loop_entry`, hybrid (`use_bm25=True`) vs dense-only (`use_bm25=False`) parity with `RetrievalEngine`, and single-pass warm `verify_encoder()` reuse across queries.
     - `test_zero_result_diagnostics_and_strict_errors`: verified impossible queries return `results=[]` with complete `diagnostics` without relaxing constraints; invalid queries, reversed bounds, text queries without encoder, and missing WAV files raise explicit errors.
     - `test_cli_startup_errors_are_actionable`: verified missing bundle exits `2` with JSON error on `stderr` and empty `stdout`.
     - `test_fastmcp_server_and_stdio_roundtrip`: verified live `stdio` subprocess MCP client-server handshake (`list_tools`, `musa_catalog_status`, `musa_retrieve`, zero-result diagnostics, and MCP error responses).
2. **Full repository test suite (`pytest tests -q`):**
   - All `344` tests pass (`340` existing + `4` new MCP tests, with the two pre-existing deprecation/n_fft warnings; `UV_PROJECT_ENVIRONMENT` pointed at the `dev,audio,web,mcp` environment so `test_generation_runner.py`'s `uv run` subprocess sees `soundfile`).

## Limits

- Offline semantic tests use `FakeEncoder` rather than the pinned CLAP checkpoint (no `.pt` checkpoint on this macOS host); real CLAP loading continues to delegate directly to frozen `musa.retrieval.clap.ClapEncoder` and `RetrievalEngine.verify_encoder()`.
- Live REAPER DAW placement and dual-server MCP client wiring belong to `TASK-061`.
