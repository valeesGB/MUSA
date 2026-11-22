# Query planner and lightweight composition engine design v1

## State

Confirmed specification for [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md)
Milestone 1 ([TASK-064](../tasks/TASK-064-arrangement-contracts-and-design.md)).
Freezes the versioned Pydantic v2 contracts (`ArrangementPlan`, `CompositionTimeline`),
provider-agnostic OpenAI-compatible HTTP planner protocol, lightweight deterministic
composition scoring/tiling rules, default role mix table, and linkage to
[TASK-061](../tasks/TASK-061-reaper-mcp-integration.md)'s `musa_retrieve` ->
`src/musa/mcp/arrangement.py` -> REAPER `load_loops` handoff.

## Updated

2026-11-22.

## Related records

- Roadmap and tasks: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md),
  [TASK-064](../tasks/TASK-064-arrangement-contracts-and-design.md),
  [TASK-065](../tasks/TASK-065-llm-query-planner.md),
  [TASK-066](../tasks/TASK-066-lightweight-composition-engine.md),
  [TASK-067](../tasks/TASK-067-compose-cli-and-mcp-wiring.md),
  [TASK-068](../tasks/TASK-068-e2e-composition-case-study.md)
- Upstream handoff contract: [REAPER MCP integration design v1](reaper-mcp-integration-v1.md#planned-future-integration-llm-prompt-decomposition-layer---task-061-arrangement-handoff)
- Frozen retrieval contracts: [Retrieval contracts v1](retrieval-contracts-v1.md), [Engine and JSON CLI v1](engine-cli-v1.md)
- Decisions: [Decisions by topic](../decisions.md)

## Architectural boundary

MUSA separates **probabilistic natural-language decomposition** from **deterministic
retrieval and DAW timeline calculation**:

1. **LLM Query Planner (`src/musa/planner/`, `TASK-065`):** Translates one natural-language
   prompt (or a listen-and-revise follow-up) into a strict, Pydantic-validated
   `ArrangementPlan`. Does not touch audio files, retrieval internals, or REAPER.
2. **Frozen Retrieval Layer (`musa.retrieval` / `musa.mcp`, `RM-001` & `RM-008`):**
   Executes each per-role `Query` with strict constraint filtering and CLAP + BM25 + RRF
   ranking. Zero-result queries never silently relax constraints.
3. **Lightweight Deterministic Composition Engine (`src/musa/composition/`, `TASK-066`):**
   Takes `(ArrangementPlan, Mapping[Role, McpRetrieveResponse])` and deterministically
   computes playrate-aware candidate selection, bar-grid offsets/tiling/trimming, and
   default per-role mix levels, emitting a `CompositionTimeline` directly consumable by
   `src/musa/mcp/arrangement.py` and `xDarkzx/Reaper-MCP` (18-tool `musa-v1` profile).

## Frozen Pydantic v2 contracts (`schema_version = "1.0.0"`)

All contracts live in `src/musa/composition/contracts.py` and inherit from
`musa.retrieval.contracts.models.Contract` (`extra='forbid'`, `strict=True`,
`allow_inf_nan=False`), directly reusing `Query`, `Role`, `Key`, `SampleID`,
`Positive`, `Number`, `Count`, `Nonblank`, and `musa.mcp.contracts.ReaperLoopEntry`.

### Input plan contracts (LLM Query Planner output)

| Model | Key fields | Invariants |
| --- | --- | --- |
| `SectionSpec` | `name`, `start_bar: int >= 0`, `end_bar: int > 0`, `active_roles: list[Role]` | `end_bar > start_bar`; unique `active_roles` (min 1) |
| `TrackQuerySpec` | `role`, `track_name?`, `query: Query`, `volume_db?`, `pan?`, `frozen: bool = False` | If `query.role` is set, must equal `role`; `volume_db in [-60, 12]`; `pan in [-1, 1]` |
| `ArrangementPlan` | `schema_version="1.0.0"`, `user_prompt`, `project_bpm`, `beats_per_bar=4`, `key?`, `total_bars`, `sections`, `tracks`, `rationale?` | Unique `role` across `tracks`; every `section.end_bar <= total_bars`; every role in `section.active_roles` exists in `tracks`; no overlapping bar ranges for the same role across sections |

### Output timeline contracts (Composition Engine output)

| Model | Key fields | Invariants |
| --- | --- | --- |
| `ClipPlacementOp` | `section_name`, `role`, `track_name`, `sample_id`, `retrieval_rank`, `loop_entry: ReaperLoopEntry`, `raw_duration_sec`, `effective_playrate`, `stretched_duration_sec`, `duplicate_count`, `trim_length_sec?` | Cannot set both `duplicate_count > 0` and `trim_length_sec is not None`; all durations and playrate strictly positive |
| `TrackMixOp` | `track_name`, `role`, `volume_db`, `pan=0.0` | `volume_db in [-60, 12]`; `pan in [-1, 1]` |
| `CompositionError` | `role`, `section_name?`, `code`, `message` | `code in {'no_eligible_loops', 'missing_audio_file', 'missing_role_response', 'invalid_duration'}` |
| `CompositionTimeline` | `schema_version="1.0.0"`, `selection_mode`, `project_bpm`, `beats_per_bar`, `total_bars`, `placements`, `mix_ops`, `errors` | `selection_mode in {'playrate_aware', 'top1'}`; unique `mix_ops` by `track_name`; preserves failures explicitly in `errors` |

## LLM Query Planner protocol (`TASK-065`)

- **Backend:** Provider-agnostic OpenAI-compatible HTTP client (`POST {base_url}/chat/completions`)
  over `requests` using environment variables `MUSA_LLM_BASE_URL` (default
  `https://api.openai.com/v1`), `MUSA_LLM_API_KEY` (optional for local servers), and
  `MUSA_LLM_MODEL`, with `temperature=0.0` and `response_format={"type": "json_object"}`.
  API keys are never logged, serialized, or echoed in error messages. An offline
  `MockPlannerBackend` provides deterministic test and demo execution.
- **Validation & bounded repair:** Strip optional Markdown code fences, validate with
  `ArrangementPlan.model_validate_json(...)`, and on `JSONDecodeError` or
  `ValidationError` feed the diagnostic back to the backend for at most `max_retries = 2`
  repair attempts. Exhausting retries raises `PlannerValidationError` with full attempt history.
- **Catalog-capability guards:**
  - When `CatalogStatus.descriptors_loaded` is `False`, emitting acoustic descriptor
    bounds (`lfer`, `spectral_centroid_hz`, `rms_mean`) fails validation into the repair
    loop so the planner does not emit guaranteed-unsatisfiable descriptor filters.
  - When `CatalogStatus.encoder_loaded` is `True`, the prompt instructs concise English
    `query.text` phrases for CLAP + BM25 hybrid ranking.
- **Listen-and-revise preservation:** In revision mode (`QueryPlanner.revise`), untouched
  tracks must keep `frozen = True` and an identical `Query` payload; mutating a frozen
  track's query triggers a repair retry.

## Lightweight Composition Engine rules (`TASK-066`)

Chroma harmonic compatibility and LFER/spectral-centroid cross-track scoring are
explicitly out of scope for v1 so the engine remains lightweight and descriptor-optional.

### 1. Effective playrate (matching `xDarkzx/Reaper-MCP` `load_loops`)

For candidate `source_bpm` and `project_bpm` with `match_tempo=True`:

$$\text{playrate} = \arg\min_{r \in \left\{\frac{\text{project\_bpm}}{0.5 \cdot \text{source\_bpm}},\; \frac{\text{project\_bpm}}{\text{source\_bpm}},\; \frac{\text{project\_bpm}}{2.0 \cdot \text{source\_bpm}}\right\}} |r - 1.0|$$

If `source_bpm is None` or `match_tempo is False`, `playrate = 1.0`.

### 2. Candidate selection (`playrate_aware` vs. `top1`)

- **`top1`:** Selects `results[0]` (or `results[rank_override]` if explicitly requested).
- **`playrate_aware` (default):** Scores each strict hit $h$ in `response.results` by:

$$\text{score}(h) = \frac{1}{1 + 0.25 \cdot (h.\text{rank} - 1)} - 1.5 \cdot |\log_2(\text{playrate}(h))|$$

with deterministic tie-break `(-score, h.rank, h.sample_id)`.

### 3. Section bar-grid tiling and trimming

For each `(section, role)` with `section_bars = section.end_bar - section.start_bar`:

- `position_sec = bars_to_seconds(section.start_bar, project_bpm, beats_per_bar=beats_per_bar)`
- `section_len_sec = bars_to_seconds(section_bars, project_bpm, beats_per_bar=beats_per_bar)`
- `raw_duration_sec = probe_wav_duration_sec(Path(hit.resolved_audio_path))` (`soundfile.info` with stdlib `wave` fallback)
- `stretched_duration_sec = raw_duration_sec / effective_playrate`
- With grid tolerance $\varepsilon = 10^{-3}\text{ s}$:
  - If `stretched_duration_sec < section_len_sec - 1e-3`:
    `duplicate_count = max(0, floor((section_len_sec + 1e-3) / stretched_duration_sec) - 1)`, `trim_length_sec = None`.
  - Else if `stretched_duration_sec > section_len_sec + 1e-3`:
    `duplicate_count = 0`, `trim_length_sec = section_len_sec`.
  - Else (exact fit within $\varepsilon$): `duplicate_count = 0`, `trim_length_sec = None`.

### 4. Default per-role mix levels

Planner-supplied `TrackQuerySpec.volume_db` / `pan` values override these defaults:

| Role | Default `volume_db` | Default `pan` |
| --- | ---: | ---: |
| `drums` | `0.0` | `0.0` |
| `bass` | `-3.0` | `0.0` |
| `keys` | `-2.0` | `-0.15` |
| `lead` | `-1.5` | `0.15` |

## Linkage to `TASK-061` REAPER MCP handoff

Every `ClipPlacementOp.loop_entry` is a validated `musa.mcp.contracts.ReaperLoopEntry`
produced via `hit.to_reaper_loop_entry(track_name=..., position_sec=..., match_tempo=True)`.
`src/musa/mcp/arrangement.py` retains `bars_to_seconds`, `build_load_loops_plan`, and
`render_client_config` unchanged and adds `timeline_to_load_loops_payload(timeline)` so
REAPER execution uses only tools already frozen in `configs/reaper_mcp/musa-reaper-profile.json`
(`load_loops`, `item_duplicate`, `item_set_length`, `item_get_all`, `item_delete`,
`track_get_all`, `track_set_volume`, `track_set_pan`, `project_get_info`, `project_save_as`,
`project_undo`).
