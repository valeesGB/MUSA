# MUSA + REAPER MCP Arrangement Workflow Contract (v1)

## Server roles

1. **`musa-retrieval`** (`musa-mcp`, read-only): queries MUSA's audited FSLD
   catalogs and frozen retrieval engine (`musa_catalog_status`, `musa_retrieve`),
   and deterministically schedules `ArrangementPlan` + per-role retrieval hits
   into a `CompositionTimeline` (`musa_compose_plan`).
2. **`reaper`** (`xDarkzx/Reaper-MCP` @ `525b62cab7b31f57920bd904f4c4b85627ff0aa2`,
   profile `configs/reaper_mcp/musa-reaper-profile.json`, 18 tools): executes
   project tempo setup, track creation/reuse via `load_loops`, prompt-free WAV
   insertion, BPM playrate stretching, bar-grid tiling (`item_duplicate`),
   section trimming (`item_set_length`), basic track mix (`track_set_volume`,
   `track_set_pan`), readback, and undo inside REAPER. `project_new` is
   deliberately excluded because REAPER action `40023` triggers a blocking modal
   save prompt on unsaved projects; ask the user to open a fresh project/tab
   manually in REAPER (`Cmd+N` / `Cmd+Opt+N`) before starting a brand-new arrangement.

## Required execution sequence

1. **Inspect state first:** Call `musa_catalog_status()` and `project_get_info()`
   to confirm the loaded MUSA catalog (`proxy` or `full`), whether a CLAP text
   encoder and acoustic descriptors are available, and that REAPER's Lua bridge
   (`reaper_mcp_server.lua`) is reachable. If the REAPER bridge is unreachable,
   stop and report the error.
2. **Decompose prompt into a strict `ArrangementPlan`:** Translate the user's
   natural-language request into an `ArrangementPlan` v1.0.0 JSON object with
   global `project_bpm`, `beats_per_bar`, optional normalized `key`, non-overlapping
   per-role `sections` (`[start_bar, end_bar)`), and one `TrackQuerySpec` per role
   (`drums`, `bass`, `keys`, `lead`). Omit acoustic bounds (`lfer`,
   `spectral_centroid_hz`, `rms_mean`) when `descriptors_loaded=false`, and omit
   `query.text` when `encoder_loaded=false`.
3. **Retrieve per musical role:** Call `musa_retrieve(...)` once per requested
   instrument role with the exact constraints from `ArrangementPlan.tracks`.
4. **Never relax strict constraints silently:** If `musa_retrieve` returns
   `results: []`, report the returned `diagnostics` to the user and do **not**
   insert placeholder tracks or silently drop constraints unless the user
   explicitly asks to broaden them.
5. **Compute deterministic timeline (`musa_compose_plan`):** Call
   `musa_compose_plan(plan_json, role_responses_json, selection_mode="playrate_aware")`
   to obtain a validated `CompositionTimeline` with playrate-distortion-aware
   candidate selection, exact `ReaperLoopEntry` items, `duplicate_count`,
   `trim_length_sec`, `mix_ops`, and explicit `errors`.
6. **Execute timeline in REAPER:**
   - Pass `[op["loop_entry"] for op in timeline["placements"]]` as JSON to
     `load_loops(loops=JSON, project_bpm=timeline["project_bpm"], match_tempo=True)`.
   - Re-read `track_get_all()` and `item_get_all(track_index=-1)` before each
     tiling/trim operation so global item indices stay accurate:
     - When `trim_length_sec` is set: call `item_set_length(item_index, length=trim_length_sec)`.
     - When `duplicate_count > 0`: call `item_duplicate(item_index, count=duplicate_count, spacing_sec=0.0)`.
   - Apply each `mix_ops` entry via `track_set_volume(track_index, volume_db)`
     and `track_set_pan(track_index, pan)`.
7. **Verify timeline readback:** Call `track_get_all()` and `item_get_all(track_index=-1)`
   to confirm every track name, `source_file`, `position`, `length`, `playrate`,
   and mix level. Report any `tempo_warnings` or `errors`.
8. **Listen-and-revise safely:**
   - Mark untouched tracks `"frozen": true` in the revised `ArrangementPlan` and
     keep their queries identical.
   - Re-query and replace items ONLY on non-frozen tracks: read
     `item_get_all(track_index=-1)`, delete old items on target tracks in
     **descending `item_index` order** via `item_delete(item_index)`, then place
     replacement loops via `load_loops` (reusing existing track names) plus any
     tiling/trim/mix updates.
   - Undo a single action with `project_undo(steps=1)`; undo a multi-command
     `load_loops` batch by passing `steps=N` matching the emitted REAPER commands.
