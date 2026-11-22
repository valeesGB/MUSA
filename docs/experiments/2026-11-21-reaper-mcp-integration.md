# 2026-11-21 · Dual-MCP REAPER 7.84 end-to-end integration verification

## State

Recorded live integration evidence for [TASK-061](../tasks/TASK-061-reaper-mcp-integration.md)
(RM-008 Milestone 3). Verifies the portable dual-server MCP client template,
arrangement planner, live macOS REAPER 7.84 multi-track placement of real FSLD
WAVs, BPM/playrate alignment, undo reversal, and all three failure modes.
Does not make perceptual musical-quality claims.

## Environment and revision

- **Date:** 2026-11-21
- **Branch base:** `issue-128-musa-retrieval-mcp` (`a6765bc`)
- **Host OS / Arch:** macOS (Apple Silicon `arm64`)
- **DAW:** REAPER `7.84` (`/Applications/REAPER.app/Contents/MacOS/REAPER`) in an
  isolated `-cfgfile` sandbox (`/tmp/musa-rm008-live/reaper-sandbox-e2e/reaper.ini`)
- **MUSA MCP server:** `musa.mcp.server` (`CPython 3.13.9`, `mcp==1.30.0`, `uv.lock`)
- **REAPER MCP server:** `xDarkzx/Reaper-MCP` `v0.8.3` (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`,
  Apache-2.0) running with `REAPER_MCP_PROFILE_FILE=configs/reaper_mcp/musa-reaper-profile.json`
  and `REAPER_MCP_NO_SUPERSEDE=1`
- **Audio corpus:** 16-loop audited real FSLD proxy subset (`data/raw/fsld/proxy/audio/`,
  4 loops per role near 115–125 BPM; constraint-only bundle built in `/tmp/musa-rm008-live/fsld-bundle`)

## Artifacts verified

- `configs/reaper_mcp/musa-reaper-profile.json`: frozen 18-tool `musa-v1` allowlist (tightened from 22 tools on 2026-11-22 by dropping `project_new`, `project_undo_group`, `item_insert_media`, and `track_create`).
- `configs/reaper_mcp/mcp-client-config.template.json`: portable dual-server config template (placeholder variables only; zero hardcoded personal paths or credentials).
- `configs/reaper_mcp/arrangement-prompt-v1.md`: arrangement workflow and undo/abstention contract.
- `src/musa/mcp/arrangement.py`: deterministic `bars_to_seconds`, `build_load_loops_plan`, and `render_client_config`.
- `scripts/verify_reaper_mcp_e2e.py`: repeatable dual-MCP `stdio` end-to-end verification runner.
- `tests/test_reaper_arrangement.py`: offline unit tests for template portability, profile integrity, bar-to-second math, and strict error propagation.

## Commands and measured observations

1. **Offline tests (`pytest tests/test_reaper_arrangement.py tests/test_mcp_server.py -v`):**
   - `6 passed` in `2.58 s` (template portability, 22-tool profile check, bar math, planner happy/error paths, and `musa-mcp` stdio round-trip).
2. **Live dual-MCP verification (`scripts/verify_reaper_mcp_e2e.py`):**
   - Connected both real `stdio` MCP servers (`musa-retrieval`: `2` tools; `reaper`: `22` tools from `musa-reaper-profile.json`). REAPER 7.84 Lua bridge answered `project_get_info` in `2.63 s` (`track_count: 0`, `bpm: 120`).
   - **Multi-track placement of 3 real FSLD WAVs at `project_bpm=120.0` (`match_tempo=True`):**
     - `drums` (`fsld:5163`, `data/raw/fsld/proxy/audio/5163.wav`, annotated `125.0 BPM`): placed on track `0` at `position: 0`, auto-stretched to **`playrate: 0.96`** (`120 / 125`), `length: 2.0 s`.
     - `bass` (`fsld:11116`, `data/raw/fsld/proxy/audio/11116.wav`, `120.0 BPM`, key `C`): placed on track `1` at `position: 0`, `playrate: 1.0`, `length: 23.777 s`.
     - `keys` (`fsld:11526`, `data/raw/fsld/proxy/audio/11526.wav`, `120.0 BPM`, key `C`): placed on track `2` at `position: 0`, `playrate: 1.0`, `length: 3.997 s`.
     - Session readback confirmed `bpm: 120`, `track_count: 3`, `total_items: 3`, `errors: []`.
   - **Undo verification:**
     - `item_duplicate(item_index=0, count=1)` -> `total_items: 4`; `project_undo(steps=1)` undid `MCP: item_duplicate x1` -> `total_items: 3`.
     - `project_undo(steps=6)` undid all 6 labeled `load_loops` steps (`3` inserts + `3` track creations) -> `track_count: 0`, `total_items: 0`.
   - **Failure case 1 — Zero eligible loops (`role="bass", bpm_target=999.0, bpm_tolerance=0.0`):**
     - `musa_retrieve` returned `results: []` with diagnostics (`role: 4 passed / 12 failed`, `bpm: 0 passed / 16 failed`); `build_load_loops_plan` returned an explicit error; REAPER `track_count` stayed `0`.
   - **Failure case 2 — Missing WAV path (`/tmp/musa-nonexistent-loop-999999.wav`):**
     - `load_loops` returned `loops_loaded: 0`, `tracks_created: []`, and explicit `File not found` error; REAPER `track_count` stayed `0`.
   - **Failure case 3 — Disconnected REAPER Lua bridge:**
     - After stopping REAPER, `project_get_info` returned `isError: true` with `[CONNECTION_REFUSED (1001)] REAPER MCP server not running...`.

## Limits

- Live verification exercised constraint-only retrieval over 16 real FSLD proxy WAVs because no local CLAP `.pt` checkpoint is stored on this macOS host; semantic text queries follow the same `musa_retrieve` -> `load_loops` handoff once `--checkpoint` is supplied.
- Live verification drove both MCP servers programmatically via `mcp.ClientSession` rather than an external LLM host; qualitative case study and reproduction documentation belong to `TASK-062`.
