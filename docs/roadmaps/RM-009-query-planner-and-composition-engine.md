# RM-009 · LLM query planner and lightweight composition engine

| Field | Value |
| --- | --- |
| ID | RM-009 |
| Status | completed |
| Created | 2026-11-22 |
| Updated | 2026-11-22 |
| Supersedes | none |
| Replaced by | none |

## Goal and completion criteria

Implement MUSA's natural-language **LLM Query Planner** (`src/musa/planner/`) and **Lightweight Deterministic Composition Engine** (`src/musa/composition/`), directly fulfilling the 2026-11-22 integration memo in [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md#planned-future-integration-llm-prompt-decomposition-layer---task-061-arrangement-handoff). Connect a single user prompt (and iterative listen-and-revise feedback) through structured per-role `Query` generation, frozen multimodal CLAP + BM25 retrieval ([RM-001](RM-001-multimodal-retrieval.md)), deterministic playrate-aware selection and bar-grid scheduling, and live REAPER 7.84 placement ([RM-008](RM-008-reaper-mcp-integration.md)).

Complete the roadmap when all five milestones (`TASK-064`–`TASK-068`) have verified acceptance evidence: frozen arrangement/timeline contracts, an offline-tested provider-agnostic LLM query planner, an offline-tested lightweight deterministic composition engine, wired `musa-compose` CLI + `musa-mcp` helper tool, and a live single-prompt-to-REAPER case study with natural-language revision and explicit limitations.

## Scope and requirements

- **Confirmed requirements:**
  - Use a provider-agnostic OpenAI-compatible HTTP client over `requests` (already a core dependency) with `MUSA_LLM_BASE_URL`, `MUSA_LLM_API_KEY`, and `MUSA_LLM_MODEL` environment variables plus an offline `MockPlannerBackend` for deterministic tests. Never commit or log API keys.
  - Keep the Composition Engine lightweight and deterministic: multi-section bar-grid scheduling (`position_sec`, `item_duplicate`, `item_set_length`), playrate-distortion-aware candidate selection (`playrate_aware` and `top1` modes), and default per-role mix levels with planner overrides.
  - Expose the workflow both via a standalone Python API + `musa-compose` CLI (one-shot, `--dry-run`, and `--interactive` listen-and-revise modes) and via a read-only `musa_compose_plan` helper tool in `musa-mcp` with synchronized `configs/reaper_mcp/arrangement-prompt-v1.md`.
  - Reuse frozen `RM-001` retrieval contracts (`Query`, `Response`, `RetrievalEngine`) and `RM-008`'s frozen 18-tool `musa-v1` REAPER profile without altering frozen retrieval semantics, benchmark artifacts, or existing CLI/MCP behavior.
  - Never silently relax strict musical constraints on zero-result queries.
- **Outside scope:**
  - Chroma harmonic compatibility or LFER/spectral-centroid cross-track ensemble scoring (explicitly deferred to keep the composition engine lightweight and descriptor-optional).
  - Heavyweight provider-specific LLM SDK dependencies.
  - Modifying frozen `RM-001`, `RM-005`, `RM-006`, `RM-007`, or `RM-008` artifacts or the 18-tool `musa-reaper-profile.json`.
  - Perceptual musical-quality claims, aesthetic scoring, or human listening studies.

## Assumptions, proposed defaults, and open questions

- **Assumptions:** Local macOS workstation has REAPER 7.84, the pinned `xDarkzx/Reaper-MCP` (`525b62ca`) environment, the 400-loop FSLD CLAP proxy bundle (`data/processed/clap_proxy_v1/`), and the pinned CLAP checkpoint (`data/models/clap/music_audioset_epoch_15_esc_90.14.pt`) outside Git.
- **Proposed defaults:**
  - Pydantic v2 `Contract` (`extra='forbid'`, `strict=True`, `allow_inf_nan=False`) for `ArrangementPlan` and `CompositionTimeline` (frozen in `TASK-064`).
  - Bounded validation-repair loop (`max_retries=2`) in `QueryPlanner` and `descriptors_loaded=False` guard against emitting acoustic bounds when descriptor manifests are absent.
  - Playrate-aware selection score `1 / (1 + 0.25 * (rank - 1)) - 1.5 * |log2(playrate)|` with canonical `(rank, sample_id)` tie-break.
  - Default role mix: `drums` `0.0 dB` (`pan 0.0`), `bass` `-3.0 dB` (`pan 0.0`), `keys` `-2.0 dB` (`pan -0.15`), `lead` `-1.5 dB` (`pan 0.15`).
- **Open questions:** Which concrete OpenAI-compatible model endpoint will be pinned for the live `TASK-068` case study run (recorded with exact model identifier and sanitized receipts in `TASK-068`)?

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Contracts & Design | Freeze `ArrangementPlan` / `CompositionTimeline` Pydantic contracts (`src/musa/composition/contracts.py`) and `docs/design/query-planner-composition-v1.md` | Schema validation suite (`tests/test_composition_contracts.py`) passes; design doc registered | [TASK-064](../tasks/TASK-064-arrangement-contracts-and-design.md) |
| 2 | LLM Query Planner | Implement OpenAI-compatible HTTP backend, `MockPlannerBackend`, prompt/revision builders, and bounded validation-repair loop (`src/musa/planner/`) | Offline `tests/test_query_planner.py` passes (valid plan, repair, exhaustion, revision freeze, redaction) | [TASK-065](../tasks/TASK-065-llm-query-planner.md) |
| 3 | Lightweight Composition Engine | Implement WAV duration probe, playrate-aware candidate selection, bar-grid tiling/trimming, role mix defaults, and `arrangement.py` bridge (`src/musa/composition/engine.py`) | Offline `tests/test_composition_engine.py` passes; zero-result/missing-WAV errors preserved | [TASK-066](../tasks/TASK-066-lightweight-composition-engine.md) |
| 4 | CLI & MCP Wiring | Wire `musa-compose` CLI (one-shot, `--dry-run`, `--interactive`), dual-MCP executor, read-only `musa_compose_plan` tool in `musa-mcp`, and updated `arrangement-prompt-v1.md` | Offline `tests/test_compose_cli_and_mcp.py` + `stdio` round-trip and full suite pass | [TASK-067](../tasks/TASK-067-compose-cli-and-mcp-wiring.md) |
| 5 | E2E Case Study & Guide | Run live single-prompt -> LLM -> CLAP+BM25 (400 proxy loops) -> Composition -> REAPER 7.84 multi-section session + revision + negative control; publish guide | Dated experiment record, `.rpp` snapshots, sanitized JSON receipts, and reproduction guide verified | [TASK-068](../tasks/TASK-068-e2e-composition-case-study.md) |

## Interfaces and behavior

- **Query Planner (`src/musa/planner/`):** Accepts `(user_prompt, catalog_status)` for initial planning or `(previous_plan, revision_prompt, session_readback, catalog_status)` for listen-and-revise. Outputs a validated `ArrangementPlan` whose per-role `TrackQuerySpec.query` objects conform strictly to `musa.retrieval.contracts.models.Query`. Fails explicitly via `PlannerValidationError` after exhausting bounded repair retries.
- **Composition Engine (`src/musa/composition/`):** Purely deterministic mapping `(ArrangementPlan, Mapping[Role, McpRetrieveResponse]) -> CompositionTimeline`. Reuses `bars_to_seconds` and `ReaperLoopEntry` from `src/musa/mcp/` and outputs `ClipPlacementOp` (with `duplicate_count` / `trim_length_sec`), `TrackMixOp`, and explicit `CompositionError` lists without relaxing failed role queries.
- **Orchestrator & MCP (`musa-compose`, `musa-mcp`):** Drives `musa-mcp` and `xDarkzx/Reaper-MCP` over `stdio` (or runs offline with `--dry-run`), supports interactive listen-and-revise, and exposes read-only `musa_compose_plan` for external MCP hosts.

## Validation strategy

- **Offline unit & protocol verification (`TASK-064`–`TASK-067`):** Deterministic `pytest` suites using `MockPlannerBackend`, `unittest.mock` HTTP mocks, fixture WAVs, and fixture `RetrievalEngine` bundles with zero network calls and no running REAPER instance.
- **Live end-to-end verification (`TASK-068`):** Repeatable case study script (`scripts/run_composition_case_study.py`) against the 400-loop FSLD CLAP proxy bundle, pinned CLAP checkpoint, live OpenAI-compatible LLM endpoint, and sandboxed macOS REAPER 7.84, verifying readback parity, frozen-track revision preservation, and impossible-constraint negative control. Explicitly limits claims to workflow feasibility and deterministic compliance.

## Related memory

- Confirmed scope: [Project context](../context.md)
- Decisions: [Decisions by topic](../decisions.md)
- Status: [Current status](../status.md)
- Upstream integration memo: [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md#planned-future-integration-llm-prompt-decomposition-layer---task-061-arrangement-handoff)
- Prerequisite roadmaps: [RM-001](RM-001-multimodal-retrieval.md), [RM-008](RM-008-reaper-mcp-integration.md)
- GitHub tracker: [Issue #141](https://github.com/valeesGB/MUSA/issues/141); task issues: [#142](https://github.com/valeesGB/MUSA/issues/142)–[#146](https://github.com/valeesGB/MUSA/issues/146)

## Progress and next action

- Evidence:
  - Planning: registered in [PR #147](https://github.com/valeesGB/MUSA/pull/147) (merged into `main`).
  - M1 ([TASK-064](../tasks/TASK-064-arrangement-contracts-and-design.md)): frozen [query-planner-composition-v1.md](../design/query-planner-composition-v1.md), `src/musa/composition/contracts.py`, and [contracts verification](../experiments/2026-11-22-composition-contracts.md) (`3/3` new tests, `365 passed, 1 skipped` full suite; [PR #148](https://github.com/valeesGB/MUSA/pull/148)).
  - M2 ([TASK-065](../tasks/TASK-065-llm-query-planner.md)): `src/musa/planner/` (`OpenAICompatibleBackend`, `MockPlannerBackend`, `QueryPlanner`) and [planner verification](../experiments/2026-11-22-llm-query-planner.md) (`5/5` tests; [PR #149](https://github.com/valeesGB/MUSA/pull/149)).
  - M3 ([TASK-066](../tasks/TASK-066-lightweight-composition-engine.md)): `src/musa/composition/engine.py`, `timeline_to_load_loops_payload` in `src/musa/mcp/arrangement.py`, and [engine verification](../experiments/2026-11-22-composition-engine.md) (`4/4` new tests, `14/14` combined; [PR #150](https://github.com/valeesGB/MUSA/pull/150)).
  - M4 ([TASK-067](../tasks/TASK-067-compose-cli-and-mcp-wiring.md)): `musa-compose` CLI (`src/musa/composition/cli.py`, `executor.py`), read-only `musa_compose_plan` tool in `src/musa/mcp/server.py`, synchronized `configs/reaper_mcp/arrangement-prompt-v1.md`, and [CLI/MCP verification](../experiments/2026-11-22-compose-cli-mcp.md) (`7/7` MCP/CLI tests including live `stdio` round-trip, `376 passed, 2 skipped` full suite; [PR #151](https://github.com/valeesGB/MUSA/pull/151)).
  - M5 ([TASK-068](../tasks/TASK-068-e2e-composition-case-study.md)): `scripts/run_composition_case_study.py`, live 400-loop CLAP+BM25 + REAPER 7.84 multi-section arrangement + frozen-track bass revision (`fsld:45984` -> `fsld:67193`) + impossible-constraint negative control ([case study record](../experiments/2026-11-22-query-planner-composition-case-study.md), 12 sanitized artifacts under `docs/experiments/artifacts/composition-case-study-v1/`, and [reproduction guide v1](../design/query-planner-composition-reproduction-v1.md); [PR #152](https://github.com/valeesGB/MUSA/pull/152)).
- Blockers: None.
- Next action: Review and merge the stacked RM-009 pull requests (`TASK-064`–`TASK-068`) into `main`.

## Change history

- 2026-11-22: Created draft roadmap RM-009 and decomposed into `TASK-064`–`TASK-068` ([Tracker #141](https://github.com/valeesGB/MUSA/issues/141)).
- 2026-11-22: Merged planning [PR #147](https://github.com/valeesGB/MUSA/pull/147) and completed Milestone 1 ([TASK-064](../tasks/TASK-064-arrangement-contracts-and-design.md)) freezing `ArrangementPlan` / `CompositionTimeline` contracts and `docs/design/query-planner-composition-v1.md`.
- 2026-11-22: Completed Milestone 2 ([TASK-065](../tasks/TASK-065-llm-query-planner.md)) implementing the provider-agnostic OpenAI-compatible HTTP LLM Query Planner (`src/musa/planner/`).
- 2026-11-22: Completed Milestone 3 ([TASK-066](../tasks/TASK-066-lightweight-composition-engine.md)) implementing the lightweight deterministic Composition Engine (`src/musa/composition/engine.py`) and `timeline_to_load_loops_payload`.
- 2026-11-22: Completed Milestone 4 ([TASK-067](../tasks/TASK-067-compose-cli-and-mcp-wiring.md)) wiring `musa-compose` CLI, interactive listen-and-revise loop, read-only `musa_compose_plan` MCP tool, and synchronized `arrangement-prompt-v1.md`.
- 2026-11-22: Completed Milestone 5 ([TASK-068](../tasks/TASK-068-e2e-composition-case-study.md)) and marked RM-009 completed; executed live 400-loop CLAP+BM25 + REAPER 7.84 multi-section case study with frozen-track revision and negative control, and published reproduction guide v1.
