# 2026-11-21 · REAPER MCP candidate audit on macOS REAPER 7.84

## State

Recorded observations for [TASK-059](../tasks/TASK-059-reaper-mcp-audit.md)
(RM-008 Milestone 1). Verifies upstream packaging, tool-profile filtering, and
live macOS REAPER 7.84 timeline operations across candidate Lua-bridge servers.
Does not implement `musa-mcp` (`TASK-060`) or establish musical quality.

## Question

Which existing open-source Lua-bridge REAPER MCP server passes MUSA's macOS
REAPER feasibility checklist (clean `uv` install without `reapy`, track
creation, targeted prompt-free WAV insertion, pitch-preserving BPM/playrate
alignment, undo reversal, and tool-subset filtering), or must MUSA trigger the
custom Lua-bridge fallback?

## Environment and revision

- **Date:** 2026-11-21
- **Repository base:** `docs/rm-008-reaper-mcp` (`5434145`)
- **Host OS / Arch:** macOS (Apple Silicon `arm64`)
- **DAW:** REAPER `7.84` (`/Applications/REAPER.app/Contents/MacOS/REAPER`),
  launched per candidate in an isolated temporary `-cfgfile` sandbox directory
  under `/tmp/musa-task059-audit/reaper-sandbox-*` so personal REAPER settings
  remained untouched.
- **Python / packaging:** `uv` with CPython `3.12.12` in isolated temporary
  virtual environments (`/tmp/musa-task059-audit/venv-xdarkzx`,
  `/tmp/musa-task059-audit/venv-twelvetake`).

## Audited upstream revisions

| Candidate | GitHub URL | Audited Commit SHA | License | Audit Mode |
| --- | --- | --- | --- | --- |
| `xDarkzx/Reaper-MCP` (`v0.8.3`) | `https://github.com/xDarkzx/Reaper-MCP` | `525b62cab7b31f57920bd904f4c4b85627ff0aa2` | Apache-2.0 | Source + `uv` install + live REAPER 7.84 |
| `TwelveTake-Studios/reaper-mcp` (`v1.11.0`) | `https://github.com/TwelveTake-Studios/reaper-mcp` | `3718e0158db96ca59aa9b5c982417770368bde0e` | MIT | Source + `uv` install + live REAPER 7.84 |
| `shiehn/total-reaper-mcp` | `https://github.com/shiehn/total-reaper-mcp` | `5e87d523aebda41682242f69fa2ca487289d72e3` | MIT | Source inspection |
| `bonfire-systems/reaper-mcp` (`v0.4.0`) | `https://github.com/bonfire-systems/reaper-mcp` | `e3dff9fd8e215d86462e6dd1599055a0dcd7921a` | MIT | Source inspection (`reapy` exclusion) |
| `sandraschi/reaper-mcp` | `https://github.com/sandraschi/reaper-mcp` | `3cb539ed32d369c31149549679c4ad027579645c` | MIT | Metadata/API inspection (OSC exclusion) |

## Inputs and commands

Two deterministic 48 kHz mono 16-bit PCM test WAVs were generated in
`/tmp/musa-task059-audit/wavs/`:
- `drums_120bpm.wav` — exact `2.000 s` (1 bar at 120 BPM, 220 Hz sine).
- `bass_100bpm.wav` — exact `2.400 s` (1 bar at 100 BPM, 110 Hz sine).

Each live candidate was installed in a fresh Python 3.12 `uv` venv and executed
against REAPER 7.84 launched with:

```sh
/Applications/REAPER.app/Contents/MacOS/REAPER \
  -new -nosplash -ignoreerrors -newinst \
  -cfgfile /tmp/musa-task059-audit/reaper-sandbox-<candidate>/reaper.ini \
  <candidate_lua_bridge>
```

## Measured observations

### 1. `xDarkzx/Reaper-MCP` (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`)

- **Install & tool filtering:** Installed cleanly with `uv` (`mcp[cli]>=1.0.0,<2.0.0`, no `reapy`). Built-in profiles registered `174` tools (`full`, 26 modules; `analysis_tools` skipped without optional `numpy`) and `52` tools (`minimal`, 4 modules). Passing the frozen custom `musa-v1` profile JSON via `REAPER_MCP_PROFILE_FILE` (directly re-verified on 2026-11-22 against commit `525b62cab7b31f57920bd904f4c4b85627ff0aa2` in a clean `uv` Python 3.12 venv with `mcp==1.30.0`) registered exactly **`18 / 18`** allowlisted tools across 6 modules (`skipped 21 module(s)`, `0` missing, `0` extra), confirming absence of `project_new` (excluded because REAPER action `40023` opens a blocking modal save prompt on unsaved sessions), `project_undo_group`, `item_insert_media`, `track_create`, `scan_audio_folder`, `list_audio_subfolders`, and `detect_common_bpm`.
- **Live REAPER 7.84 connectivity:** Lua bridge (`reaper_scripts/reaper_mcp_server.lua`, 6,224 lines) responded to `project_get_info` in `10.85 s` (`track_count: 0`, `bpm: 120`, `item_count: 0`).
- **Live track creation, WAV insertion & BPM playrate stretch:** Calling `load_loops` with `drums_120bpm.wav` (`position_sec=0.0`, `source_bpm=120`) and `bass_100bpm.wav` (`position_sec=2.0`, `source_bpm=100`) at `project_bpm=120.0`, `match_tempo=True` returned `errors: []`, `tracks_created: ["drums", "bass"]`, `loops_loaded: 2`, `loops_tempo_matched: 1`, and `tempo_warnings` flagging the `+20%` stretch on `bass_100bpm.wav`.
- **Live readback (`track_get_all` + `item_get_all`):**
  - Track 0 (`drums`): 1 item at `position: 0`, `length: 2`, `playrate: 1`, `source_file: "/private/tmp/musa-task059-audit/wavs/drums_120bpm.wav"`.
  - Track 1 (`bass`): 1 item at `position: 2`, `length: 2` (`2.4 / 1.2`), `playrate: 1.2`, `source_file: "/private/tmp/musa-task059-audit/wavs/bass_100bpm.wav"`.
  - Source audit confirmed `item.item_insert_media` uses `PCM_Source_CreateFromFile` + `AddMediaItemToTrack` + `AddTakeToMediaItem` (avoiding `reaper.InsertMedia` modal tempo prompts) and sets `B_PPITCH = 1` by default when `rate` is supplied.
- **Live duplication & undo:** `item_duplicate(item_index=0, count=1)` increased `total_items` from `2` to `3`. `project_undo(steps=1)` reverted `total_items` back to `2`. A subsequent `project_undo(steps=1)` after the multi-command `load_loops` call reduced `total_items` from `2` to `1` while keeping `tracks: 2`, demonstrating that multi-command IPC batches occupy multiple REAPER undo steps rather than one coalesced block.

### 2. `TwelveTake-Studios/reaper-mcp` (`3718e0158db96ca59aa9b5c982417770368bde0e`)

- **Install & tool count:** Installed cleanly with `uv` (`mcp<2.0`, no `reapy`). Registered **`188`** MCP tools with no built-in profile or allowlist filter.
- **Live REAPER 7.84 connectivity:** Lua bridge (`reaper_mcp_bridge.lua`, 8,644 lines) connected in `5.62 s` (`CountTracks` returned `0`) once directed to REAPER's actual `GetResourcePath()/Scripts/mcp_bridge_data/`.
- **Live track creation & WAV insertion:** `SetTempo(120.0)`, `InsertTrackAtIndex`, `SetTrackName`, and `InsertAudioFile` succeeded on both tracks (`drums_120bpm.wav` on track 0 at `0.0 s`, `length: 2.0 s`; `bass_100bpm.wav` on track 1 at `2.0 s`, `length: 2.4 s`, `loop_source: true`).
- **Observed gaps:**
  - `bass_100bpm.wav` stayed unstretched at `2.4 s` because `reaper_mcp_server.py` exposes no per-item/take playrate tool (`set_play_rate` controls global transport rate only) and `reaper_mcp_bridge.lua` has `0` references to `B_PPITCH`.
  - `InsertAudioFile` delegates to `reaper.InsertMedia` via track-selection and edit-cursor save/restore, which remains susceptible to REAPER's modal tempo-import dialog on tempo-tagged WAV loops.
  - Undo in the Python server maps to `Undo_DoUndo2` (`undo` tool; 16 `Undo_BeginBlock` sites in Lua); calling raw `"Undo"` on the bridge returned `Unknown function: Undo`.

### 3. Source-audited rejections

- **`shiehn/total-reaper-mcp` (`5e87d523aebda41682242f69fa2ca487289d72e3`):** ~801 async tool functions across `server/tools` and `server/dsl`; `lua/mcp_bridge.lua` (4,267 lines) contains `0` occurrences of `D_PLAYRATE` and `0` occurrences of `B_PPITCH`; `pyproject.toml` leaves `mcp>=1.1.2` unbounded (incompatible with `mcp 2.0.0`); repository commits `.venv` and `.venv-new` directories directly into Git.
- **`bonfire-systems/reaper-mcp` (`e3dff9fd8e215d86462e6dd1599055a0dcd7921a`):** Depends on `python-reapy>=0.10.0` with `0` Lua files; excluded under the macOS `reapy` exclusion rule.
- **`sandraschi/reaper-mcp` (`3cb539ed32d369c31149549679c4ad027579645c`):** OSC-based DAW automation; excluded because OSC cannot insert local WAV files onto target tracks or manipulate per-item playrate/length properties.

## Outcome and limits

- **Decision:** Freeze `xDarkzx/Reaper-MCP` (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`) with the 18-tool `musa-v1` profile in [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md).
- **Limits:** Live tests used two synthetic mono WAVs without embedded ACID tempo chunks and verified bridge execution directly via Python rather than through a full LLM MCP client loop. Multi-track FSLD WAV tests, LLM prompt wiring, and disconnected-bridge failure tests belong to `TASK-061`.
