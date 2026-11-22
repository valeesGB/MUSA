# REAPER MCP integration design v1

## State

Confirmed for RM-008 Milestone 1 (`TASK-059`). Upstream server selection, pinned
commit, 18-tool allowlist profile, and MUSA–REAPER interface contract are frozen
after source inspection and live macOS REAPER 7.84 verification recorded in
[2026-11-21 REAPER MCP audit](../experiments/2026-11-21-reaper-mcp-audit.md).
The MUSA retrieval MCP wrapper (`TASK-060`), client wiring (`TASK-061`), and
qualitative case study (`TASK-062`) remain unimplemented.

## Updated

2026-11-22.

## Related records

- Index: [Design index](index.md)
- Roadmap and tasks: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md),
  [TASK-059](../tasks/TASK-059-reaper-mcp-audit.md),
  [TASK-060](../tasks/TASK-060-musa-retrieval-mcp.md),
  [TASK-061](../tasks/TASK-061-reaper-mcp-integration.md),
  [TASK-062](../tasks/TASK-062-reaper-case-study.md)
- Decisions: [Decisions by topic](../decisions.md)
- Verification evidence: [2026-11-21 REAPER MCP audit](../experiments/2026-11-21-reaper-mcp-audit.md)
- Retrieval engine API: [Engine and JSON CLI v1](engine-cli-v1.md), [Retrieval contracts v1](retrieval-contracts-v1.md)

## Candidate audit summary (macOS REAPER 7.84)

Three open-source Lua-bridge REAPER MCP servers were audited against a uniform
checklist (source inspection for all three; live macOS Apple Silicon REAPER 7.84
sandbox verification for the two clean-packaging candidates). Two non-Lua
architectures (`reapy` and OSC-only) were audited at source level and explicitly
excluded.

| Candidate | Architecture & License | Pinned SHA Audited | Install (`uv` / Py 3.12) | Track Create & WAV Insert | BPM / Playrate (`D_PLAYRATE` + `B_PPITCH`) | Undo | Tool Count & Filtering | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **`xDarkzx/Reaper-MCP`** (v0.8.3) | Python FastMCP + Lua file IPC (`$TMPDIR/reaper_mcp`), **Apache-2.0** | `525b62cab7b31f57920bd904f4c4b85627ff0aa2` | Pass (`mcp[cli]>=1.0.0,<2.0.0`, no `reapy`) | **Pass (live REAPER 7.84).** Prompt-free `PCM_Source_CreateFromFile` + `AddMediaItemToTrack`; `load_loops` auto-creates named tracks and returns `source_file` | **Pass (live REAPER 7.84).** `load_loops` accepts explicit `source_bpm`, selects half/1x/2x ratio, sets `D_PLAYRATE`, `B_PPITCH=1`, and resizes `D_LENGTH = len / rate` | **Pass (live REAPER 7.84).** `project_undo(steps=N)` + 35 `Undo_BeginBlock` sites; multi-command batch undo requires `steps=N` (see limits) | **174 full / 52 minimal / 18 custom** via native `REAPER_MCP_PROFILE_FILE` or `REAPER_MCP_INCLUDE_TOOLS` | **Selected (Frozen)** |
| **`TwelveTake-Studios/reaper-mcp`** (v1.11.0) | Python FastMCP + Lua file IPC (`<ResourcePath>/Scripts/mcp_bridge_data`), **MIT** | `3718e0158db96ca59aa9b5c982417770368bde0e` | Pass (`mcp<2.0`, no `reapy`) | **Partial (live REAPER 7.84).** `InsertAudioFile` succeeded on plain WAVs, but wraps `reaper.InsertMedia` (selection/cursor save-restore), which can hang on REAPER's modal ACID tempo-import dialog | **Fail.** No per-item/take playrate tool (`set_play_rate` is global transport only); `B_PPITCH` count = 0; 100 BPM WAV remained unstretched (`2.4s` at 120 BPM) | **Pass (source).** `undo` calls `Undo_DoUndo2`; 16 `Undo_BeginBlock` sites | **188 tools**, no built-in profile or allowlist filtering | Rejected (fails BPM stretch & filtering) |
| **`shiehn/total-reaper-mcp`** | Python MCP + Lua file IPC (`lua/mcp_bridge.lua`), **MIT** | `5e87d523aebda41682242f69fa2ca487289d72e3` | Fail packaging hygiene (unbounded `mcp>=1.1.2` breaks on `mcp 2.0`; `.venv` & `.venv-new` committed in git) | Source-only: mixes `InsertMedia` and empty-item `AddMediaItemToTrack` | **Fail.** 0 occurrences of `D_PLAYRATE` and 0 occurrences of `B_PPITCH` in `lua/mcp_bridge.lua` | Source-only: 2 `Undo_BeginBlock` sites | **~801 async tool defs**; category profiles in `tool_profiles.py` | Rejected (no item playrate; packaging defects) |

### Excluded non-Lua architectures

- **`reapy`-based servers** (reference audited: `bonfire-systems/reaper-mcp` v0.4.0, MIT, commit `e3dff9fd8e215d86462e6dd1599055a0dcd7921a`, depending on `python-reapy>=0.10.0` with 0 Lua files): **excluded.** REAPER's Python ReaScript integration requires binding REAPER to a matching shared `libpython3.x.dylib`, which is brittle on macOS Apple Silicon and conflicts with MUSA's isolated `uv` virtual environments.
- **OSC-only servers** (reference audited: `sandraschi/reaper-mcp`, MIT, commit `3cb539ed32d369c31149549679c4ad027579645c`): **excluded.** REAPER's OSC control surface protocol targets transport and mixer messages and cannot insert local WAV files onto named tracks, set per-take `D_PLAYRATE`/`B_PPITCH`/`D_LENGTH`, or return structured item/file readback required for iterative arrangement revision.

## Frozen upstream selection (Option A passed; fallback not triggered)

Because `xDarkzx/Reaper-MCP` passed every macOS REAPER 7.84 gate (install without `reapy`, track creation, prompt-free targeted WAV insertion, pitch-preserving BPM playrate alignment, undo reversal, and exact tool allowlisting), **Option A (upstream reuse) is frozen** and the custom Lua-bridge fallback (Option B) is not triggered.

- **Repository:** `https://github.com/xDarkzx/Reaper-MCP`
- **Version / Commit SHA:** `v0.8.3` / `525b62cab7b31f57920bd904f4c4b85627ff0aa2`
- **License:** Apache-2.0
- **Lua bridge file:** `reaper_scripts/reaper_mcp_server.lua` (loaded inside REAPER; communicates via `$TMPDIR/reaper_mcp` atomic JSON files matching Python's `tempfile.gettempdir()`)
- **Python runtime constraint:** Python 3.12 in a separate `uv` environment (`mcp[cli]>=1.0.0,<2.0.0`), leaving MUSA's frozen audio/CLAP environments untouched.
- **Client compatibility note:** Set `REAPER_MCP_NO_SUPERSEDE=1` when connecting from clients that spawn multiple connections under one parent PID (e.g., Claude Desktop), per upstream `reaper_mcp/main.py`.

### Frozen 18-tool MUSA profile (`musa-v1`)

Configure `xDarkzx/Reaper-MCP` using `REAPER_MCP_PROFILE_FILE` pointing to a JSON/TOML profile restricting registration from 174 tools to **18 tools across 6 modules** (verified `18/18` registered):

```json
{
  "name": "musa-v1",
  "include_modules": [
    "project_tools",
    "transport_tools",
    "track_tools",
    "item_tools",
    "chops_tools",
    "loops_tools"
  ],
  "include_tools": [
    "project_get_info",
    "project_save_as",
    "project_undo",
    "transport_set_bpm",
    "transport_play",
    "transport_stop",
    "track_get_all",
    "track_set_volume",
    "track_set_pan",
    "track_set_mute",
    "track_set_solo",
    "item_get_all",
    "item_delete",
    "item_move",
    "item_set_length",
    "take_set_playrate",
    "item_duplicate",
    "load_loops"
  ],
  "instruction_packs": ["core"]
}
```

**Deliberate exclusions from the allowlist:**
- `project_new`: calls REAPER action `40023` (*File: New project*), which pops up a modal *"Save project before closing?"* prompt on unsaved projects and blocks the Lua `defer()` bridge; users open blank projects/tabs manually in REAPER.
- `project_undo_group`: REAPER does not coalesce separate `defer()` IPC ticks into one undo block, so rollbacks use `project_undo(steps=N)` directly.
- `item_insert_media` and `track_create`: redundant with `load_loops`, which already creates/reuses named tracks and applies pitch-preserving BPM stretching; excluding them prevents agents from inserting unstretched audio accidentally.
- `scan_audio_folder`, `list_audio_subfolders`, `detect_common_bpm`: excluded so agents cannot bypass `musa_retrieve` to scan local folders by filename.

## MUSA–REAPER interface contract (inputs for TASK-060 and TASK-061)

MUSA operates as **two composable local `stdio` MCP servers** inside the MCP client:

1. **MUSA Retrieval MCP (`musa-mcp`, to be implemented in `TASK-060`):**
   - **Role:** Read-only retrieval over MUSA's frozen FSLD portable bundles via `musa.retrieval.RetrievalEngine` (one initialized engine/encoder reused per server process; third-party CLAP output redirected to `stderr` so `stdout` carries exclusively JSON-RPC).
   - **Required tools:**
     - `musa_catalog_status()`: returns active catalog (`proxy` or `full`), bundle/artifact references, loaded candidate count, whether a CLAP text encoder is loaded, and whether acoustic descriptors are loaded.
     - `musa_retrieve(query)`: accepts MUSA's frozen `Query` contract fields (`text`, `role`, `bpm`, `key`, `acoustics`, `top_k`, `use_bm25`) and returns the validated `Response` payload **plus** an explicit `resolved_audio_path` (absolute local filesystem path verified to exist under `audio_root`) and effective BPM (`annotated` before `estimated`, matching `musa.retrieval.filters` precedence) for each `RankedResult`.
   - **Invariants:** Never relaxes constraints on zero-result queries; returns `results: []` with complete `diagnostics` or a structured MCP tool error on invalid input/missing files. Never writes to REAPER or mutates audio/catalog files.

2. **REAPER DAW MCP (`xDarkzx/Reaper-MCP` @ `525b62ca`, profile `musa-v1`, wired in `TASK-061`):**
   - **Primary arrangement handoff (`musa_retrieve` -> `load_loops`):**
     Each selected `RankedResult` maps deterministically to one entry in `load_loops(loops=JSON, project_bpm=target_bpm, match_tempo=True)`:
     - `track_name`: musical role label (e.g., `drums`, `bass`, `keys`, `lead`) or explicit role slot.
     - `file_path`: `resolved_audio_path` (absolute path; satisfies `safe_path` requirement in `reaper_mcp_shared/path_safety.py`).
     - `position_sec`: target timeline offset in seconds (`bar_index * beats_per_bar * 60.0 / project_bpm`).
     - `source_bpm`: effective BPM reported by `musa_retrieve` (passed explicitly because FSLD filenames do not reliably embed BPM tokens).
   - **Loop repetition & revision:** Because `xDarkzx/Reaper-MCP`'s internal `item_insert_media` handler does not explicitly set `B_LOOPSRC`, repeating a loop across additional bars uses `item_duplicate(item_index, count, spacing_sec=0.0)` (verified live on REAPER 7.84). Swapping a track loop during listen-and-revise uses `item_get_all(track_index)` -> `item_delete(item_index)` -> `load_loops(...)` (reusing the named track and applying BPM alignment automatically), with `take_set_playrate(...)` available for manual stretch overrides.
   - **Readback & undo verification:** Clients verify session state with `project_get_info`, `track_get_all`, and `item_get_all` (confirming `source_file`, `position`, `length`, and `playrate`). Because REAPER does not coalesce separate `defer()` IPC ticks into a single undo entry, reverting a single command uses `project_undo(steps=1)` while reverting a multi-command batch (`load_loops`) uses `project_undo(steps=N)` matching the emitted command count.

## Known limitations and future direction

- **Multi-command undo granularity:** Verified live on REAPER 7.84 that `project_undo(steps=1)` after a 2-loop `load_loops` call undid only the final media insert (`items: 2 -> 1`, `tracks: 2`) rather than the whole batch; rolling back a full batch requires `project_undo(steps=N)`.
- **No non-blocking project reset:** Upstream `project_new` triggers REAPER action `40023` (*File: New project*), which blocks the Lua bridge with a modal save prompt whenever the open project is dirty; it is therefore excluded from the `musa-v1` allowlist.
- **No explicit `B_LOOPSRC` toggle in pinned upstream:** Extending a loop beyond one cycle relies on `item_duplicate` rather than toggling loop-source playback and resizing the item edge.
- **Dependency separation & upstream quirks:** `xDarkzx/Reaper-MCP` requires an isolated `mcp[cli]>=1.0.0,<2.0.0` environment, explicit `-m reaper_mcp.main` invocation, `REAPER_MCP_NO_SUPERSEDE=1` for multi-connection hosts, and external allowlist filtering (`REAPER_MCP_PROFILE_FILE`) to strip 156 unneeded tools.

### Planned future work: custom MUSA REAPER MCP server from scratch

While reusing `xDarkzx/Reaper-MCP` with the 18-tool `musa-v1` allowlist is frozen for the BSc thesis scope (`RM-008`), **future post-thesis work plans to build a dedicated MUSA REAPER MCP server and minimal Lua ReaScript bridge from scratch** specifically to remedy the upstream problems documented above:
1. **Atomic single-block batch undo:** Execute multi-track arrangement placements inside a single Lua handler wrapped in one `Undo_BeginBlock` / `Undo_EndBlock` so `Cmd+Z` / `undo(1)` reverts an entire arrangement pass cleanly.
2. **Non-blocking fresh project tabs:** Support starting a new arrangement cleanly via REAPER's new-project-tab workflow (action `40859`) without triggering a modal save prompt on an existing dirty session.
3. **Native `B_LOOPSRC` + pitch-preserving stretch in one domain primitive:** Combine `PCM_Source_CreateFromFile`, `AddMediaItemToTrack`, `D_PLAYRATE`, `B_PPITCH=1`, `B_LOOPSRC=1`, and bar-aligned `D_LENGTH` inside a single Pydantic-validated arrangement tool.
4. **Minimal native tool surface & offline testability:** Expose only MUSA's domain-level tools natively without third-party profile filtering, client-supersede workarounds, or external dependency pin drift, with full offline unit coverage over bridge payloads and `.rpp` exports.

### Planned future integration: LLM prompt-decomposition layer -> TASK-061 arrangement handoff

> **Integration memo (2026-11-22):** In `RM-008` v1, [TASK-061](../tasks/TASK-061-reaper-mcp-integration.md) assumes either an external MCP host LLM following `configs/reaper_mcp/arrangement-prompt-v1.md` or pre-split per-role requests (`drums`, `bass`, `keys`, etc.). When MUSA implements its dedicated **LLM prompt-decomposition component** (splitting a single natural-language user prompt into per-role musical queries and timeline layout), that component **must link directly into `TASK-061`'s retrieval-to-DAW handoff**:

1. **Prompt -> per-role structured queries:** Emit one validated MUSA `Query` / `musa_retrieve` request per decomposed musical role (`role`, optional `text`, `bpm_target`, `bpm_tolerance`, `key`, `acoustics`, `top_k`) without silently relaxing strict constraints when a role returns zero hits.
2. **Per-role responses -> deterministic REAPER placement plan:** Pass the resulting `Mapping[str, McpRetrieveResponse]`, target `project_bpm`, and per-role `start_bars` / `rank_indices` directly into `src/musa/mcp/arrangement.py` (`build_load_loops_plan`, `bars_to_seconds`) to produce `ReaperLoopEntry` items for REAPER's `load_loops` tool (or its future custom MUSA REAPER MCP equivalent).
3. **Prompt contract & test synchronization:** Keep `configs/reaper_mcp/arrangement-prompt-v1.md` aligned with the decomposition schema (including listen-and-revise track swap requests) and add end-to-end tests covering decomposed prompt -> `musa_retrieve` -> `build_load_loops_plan`.
