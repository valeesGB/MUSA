# MUSA + REAPER MCP Arrangement Workflow Contract (v1)

## Server roles

1. **`musa-retrieval`** (`musa-mcp`, read-only): queries MUSA's audited FSLD
   catalogs and frozen retrieval engine (`musa_catalog_status`, `musa_retrieve`).
2. **`reaper`** (`xDarkzx/Reaper-MCP` @ `525b62cab7b31f57920bd904f4c4b85627ff0aa2`,
   profile `configs/reaper_mcp/musa-reaper-profile.json`, 18 tools): executes
   project tempo setup, track creation/reuse via `load_loops`, prompt-free WAV
   insertion, BPM playrate stretching, basic track mix, readback, and undo inside
   REAPER. `project_new` is deliberately excluded because REAPER action `40023`
   triggers a blocking modal save prompt on unsaved projects; ask the user to
   open a fresh project/tab manually in REAPER (`Cmd+N` / `Cmd+Opt+N`) before
   starting a brand-new arrangement.

## Required execution sequence

1. **Inspect state first:** Call `musa_catalog_status()` and `project_get_info()`
   to confirm the loaded MUSA catalog (`proxy` or `full`), whether a CLAP text
   encoder is available, and that REAPER's Lua bridge (`reaper_mcp_server.lua`)
   is reachable. If the REAPER bridge is unreachable, stop and report the error.
2. **Retrieve per musical role:** Call `musa_retrieve(...)` once per requested
   instrument role (`drums`, `bass`, `keys`, `lead`) with explicit musical
   constraints (`role`, `bpm_target`, `bpm_tolerance`, optional `key`, optional
   acoustic bounds, optional English `text` when `encoder_loaded=true`).
3. **Never relax strict constraints silently:** If `musa_retrieve` returns
   `results: []`, report the returned `diagnostics` to the user and do **not**
   insert placeholder tracks or silently drop constraints unless the user
   explicitly asks to broaden them.
4. **Place loops via `load_loops`:** Convert each selected hit into one JSON
   entry:
   - `track_name`: musical role (e.g., `"drums"`, `"bass"`, `"keys"`).
   - `file_path`: exact `resolved_audio_path` from `musa_retrieve` (absolute path).
   - `position_sec`: `bar_index * beats_per_bar * 60.0 / project_bpm` (`0.0` for bar 1).
   - `source_bpm`: exact `effective_bpm` from `musa_retrieve` (always pass
     explicitly because FSLD filenames do not reliably encode BPM).
   Call `load_loops(loops=JSON, project_bpm=target_bpm, match_tempo=True)`.
5. **Verify timeline readback:** Call `track_get_all()` and `item_get_all()` to
   confirm every track name, `source_file`, `position`, `length`, and `playrate`.
   Report any `tempo_warnings` or `errors` returned by `load_loops`.
6. **Extend or revise safely:**
   - Repeat a loop across extra bars with `item_duplicate(item_index, count, spacing_sec=0.0)`.
   - Swap a single track during listen-and-revise by reading `item_get_all(track_index)`,
     deleting old item(s) with `item_delete(item_index)`, and placing the replacement
     candidate via `load_loops` (with the same `track_name` so the existing track is reused).
   - Undo a single action with `project_undo(steps=1)`; undo a multi-command
     `load_loops` batch by passing `steps=N` matching the emitted REAPER commands
     (1 BPM call + 1 per created track + 1 per inserted item).
