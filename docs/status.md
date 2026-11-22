# Current project status

## RM-009 completed (TASK-068 live composition case study & reproduction guide) — 2026-11-22

[TASK-068](tasks/TASK-068-e2e-composition-case-study.md) ([Issue #146](https://github.com/valeesGB/MUSA/issues/146))
completed Milestone 5 and finished [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md)
([Tracker #141](https://github.com/valeesGB/MUSA/issues/141)). Executed `scripts/run_composition_case_study.py`
live against all **400 audited FSLD proxy loops** (`data/processed/clap_proxy_v1`, pinned CLAP checkpoint
`music_audioset_epoch_15_esc_90.14.pt`, `encoder_loaded=true`, `encoder_verified=true`) and sandboxed
macOS REAPER 7.84 (`xDarkzx/Reaper-MCP` `525b62ca`, 18-tool `musa-v1` profile) using deterministic
`MockPlannerBackend`: placed a 2-section 8-bar 120 BPM C-major arrangement (`9` REAPER items across
`drums`, `keys`, `bass` with bar-grid tiling and default role mix), executed a natural-language
listen-and-revise swap preserving all 8 frozen `drums`/`keys` items while swapping `bass`
`fsld:45984` -> `fsld:67193` (auto-tiled `2×` to `10` total items) and lowering `keys` to `-4.0 dB`,
and verified an impossible-tempo (`99999 BPM`) negative control with zero REAPER corruption.
Saved 12 sanitized artifacts under `docs/experiments/artifacts/composition-case-study-v1/`,
published the [case study record](experiments/2026-11-22-query-planner-composition-case-study.md)
and [reproduction guide v1](design/query-planner-composition-reproduction-v1.md).
[PR #152](https://github.com/valeesGB/MUSA/pull/152) is open for review against `main`,
unmerged; issue #146 stays open until merge (stacked on PRs #148–#151).
Workflow demonstration only; perceptual musical quality remains unassessed.

## TASK-067 `musa-compose` CLI and `musa_compose_plan` MCP wiring verified — 2026-11-22

[TASK-067](tasks/TASK-067-compose-cli-and-mcp-wiring.md) ([Issue #145](https://github.com/valeesGB/MUSA/issues/145))
completed Milestone 4 of [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md).
Implemented `src/musa/composition/executor.py` and `src/musa/composition/cli.py`
(`musa-compose` entry point in `pyproject.toml`, supporting one-shot, `--dry-run`,
`--planner-backend mock`, and `--interactive` listen-and-revise modes), added read-only
`musa_compose_plan` to `src/musa/mcp/server.py`, and synchronized
`configs/reaper_mcp/arrangement-prompt-v1.md`. Verified `7/7` CLI/MCP tests (including
live `stdio` subprocess round-trips under `mcp 1.30.0`) and `376 passed, 2 skipped`
across the full repository suite
([verification record](experiments/2026-11-22-compose-cli-mcp.md)).
[PR #151](https://github.com/valeesGB/MUSA/pull/151) is open for review against `main`,
unmerged; issue #145 stays open until merge.
Next: [TASK-068](tasks/TASK-068-e2e-composition-case-study.md) ([Issue #146](https://github.com/valeesGB/MUSA/issues/146)).

## TASK-066 lightweight deterministic composition engine verified — 2026-11-22

[TASK-066](tasks/TASK-066-lightweight-composition-engine.md) ([Issue #144](https://github.com/valeesGB/MUSA/issues/144))
completed Milestone 3 of [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md).
Implemented `src/musa/composition/engine.py` (WAV header duration probing, half/1x/2x
playrate matching `xDarkzx/Reaper-MCP`, deterministic `playrate_aware`/`top1` candidate
selection, multi-section bar-grid tiling/trimming, default role mix with planner overrides,
and strict failure accounting) plus backwards-compatible `timeline_to_load_loops_payload`
in `src/musa/mcp/arrangement.py`, verified offline (`4/4` new tests, `14/14` combined;
[verification record](experiments/2026-11-22-composition-engine.md)).
[PR #150](https://github.com/valeesGB/MUSA/pull/150) is open for review against `main`,
unmerged; issue #144 stays open until merge.
Next: [TASK-067](tasks/TASK-067-compose-cli-and-mcp-wiring.md) ([Issue #145](https://github.com/valeesGB/MUSA/issues/145)).

## TASK-065 provider-agnostic LLM query planner verified — 2026-11-22

[TASK-065](tasks/TASK-065-llm-query-planner.md) ([Issue #143](https://github.com/valeesGB/MUSA/issues/143))
completed Milestone 2 of [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md).
Implemented `src/musa/planner/` (`OpenAICompatibleBackend` over `requests` with API-key
redaction, `MockPlannerBackend`, initial/revision prompt builders, and `QueryPlanner`
with bounded repair retries, catalog capability guards, and frozen-track revision enforcement)
and verified offline (`5/5` planner tests;
[verification record](experiments/2026-11-22-llm-query-planner.md)).
[PR #149](https://github.com/valeesGB/MUSA/pull/149) is open for review against `main`,
unmerged; issue #143 stays open until merge.
Next: [TASK-066](tasks/TASK-066-lightweight-composition-engine.md) ([Issue #144](https://github.com/valeesGB/MUSA/issues/144)).

## TASK-064 RM-009 contracts and design frozen — 2026-11-22

[TASK-064](tasks/TASK-064-arrangement-contracts-and-design.md) ([Issue #142](https://github.com/valeesGB/MUSA/issues/142))
completed Milestone 1 of [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md).
Published [query-planner-composition-v1.md](design/query-planner-composition-v1.md),
implemented strict Pydantic v2 contracts (`ArrangementPlan`, `SectionSpec`,
`TrackQuerySpec`, `CompositionTimeline`, `ClipPlacementOp`, `TrackMixOp`,
`CompositionError`) in `src/musa/composition/contracts.py`, and verified offline
(`3/3` contract tests, `365 passed, 1 skipped` full suite;
[verification record](experiments/2026-11-22-composition-contracts.md)).
[PR #148](https://github.com/valeesGB/MUSA/pull/148) is open for review against `main`,
unmerged; issue #142 stays open until merge.
Next: [TASK-065](tasks/TASK-065-llm-query-planner.md) ([Issue #143](https://github.com/valeesGB/MUSA/issues/143)).

## RM-009 draft planning registered — 2026-11-22

Registered draft [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md)
([Tracker #141](https://github.com/valeesGB/MUSA/issues/141)) and five todo tasks
([TASK-064](tasks/TASK-064-arrangement-contracts-and-design.md)–[TASK-068](tasks/TASK-068-e2e-composition-case-study.md),
Issues [#142](https://github.com/valeesGB/MUSA/issues/142)–[#146](https://github.com/valeesGB/MUSA/issues/146))
on documentation branch `docs/rm-009-query-planner-composition`
([PR #147](https://github.com/valeesGB/MUSA/pull/147), open for review against `main`,
unmerged). Scope covers a
provider-agnostic OpenAI-compatible HTTP LLM Query Planner (`src/musa/planner/`), a
lightweight deterministic Composition Engine (`src/musa/composition/` — playrate-aware
selection, bar-grid scheduling, default role mix), `musa-compose` CLI with interactive
listen-and-revise mode, read-only `musa_compose_plan` helper in `musa-mcp`, and a live
single-prompt REAPER 7.84 case study. Planning only; no implementation or experiment
acceptance is claimed yet. Next: review planning PR, then execute
[TASK-064](tasks/TASK-064-arrangement-contracts-and-design.md) ([Issue #142](https://github.com/valeesGB/MUSA/issues/142)).

## RM-008 completed (TASK-062 case study & reproduction guide) — 2026-11-22

[TASK-062](tasks/TASK-062-reaper-case-study.md) ([Issue #130](https://github.com/valeesGB/MUSA/issues/130))
completed Milestone 4 and finished [RM-008](roadmaps/RM-008-reaper-mcp-integration.md)
([Tracker #126](https://github.com/valeesGB/MUSA/issues/126)). Executed a live
macOS REAPER 7.84 3-track groove case study using **multimodal CLAP + BM25 hybrid
retrieval over all 400 audited FSLD proxy loops** (dense bundle extracted on
`valerio-ws` RTX 4070; pinned checkpoint `music_audioset_epoch_15_esc_90.14.pt`
verified on Apple Silicon CPU with `encoder_loaded=true`, `encoder_verified=true`)
plus a listen-and-revise bass swap (`fsld:45984` -> `fsld:67193` preserving
`-3.0 dB` track mix), saved sanitized retrieval receipts and `.rpp` project
snapshots under `docs/experiments/artifacts/reaper-case-study-v1/`, and published
the [case study record](experiments/2026-11-21-reaper-case-study.md) and
[reproduction guide](design/reaper-mcp-reproduction-v1.md). [PR #138](https://github.com/valeesGB/MUSA/pull/138)
is open for review against `main`, unmerged; issue #130 stays open until merge.
Workflow demonstration only; perceptual musical quality remains unassessed.

## TASK-061 dual-MCP REAPER integration verified — 2026-11-21

[TASK-061](tasks/TASK-061-reaper-mcp-integration.md) ([Issue #129](https://github.com/valeesGB/MUSA/issues/129))
completed Milestone 3 of [RM-008](roadmaps/RM-008-reaper-mcp-integration.md).
Added portable dual-MCP configuration (`configs/reaper_mcp/`), arrangement
planner (`src/musa/mcp/arrangement.py`), offline tests (`tests/test_reaper_arrangement.py`),
and live end-to-end verification (`scripts/verify_reaper_mcp_e2e.py`) on macOS
REAPER 7.84 confirming 3-track real FSLD WAV placement, `125 -> 120 BPM`
`playrate=0.96` alignment, single-step and 6-step batch undo reversal, and
explicit zero-result, missing-WAV, and disconnected-bridge failure handling
([integration evidence](experiments/2026-11-21-reaper-mcp-integration.md)).
[PR #137](https://github.com/valeesGB/MUSA/pull/137) is open for review against `main`, unmerged;
issue #129 stays open until merge. Follow-up memo recorded in
[REAPER MCP integration design v1](design/reaper-mcp-integration-v1.md) and
[TASK-061](tasks/TASK-061-reaper-mcp-integration.md) so the upcoming LLM
prompt-decomposition component links directly into `TASK-061`'s
`musa_retrieve` -> `build_load_loops_plan` arrangement handoff.
Next for RM-008: [TASK-062](tasks/TASK-062-reaper-case-study.md) ([Issue #130](https://github.com/valeesGB/MUSA/issues/130)).

## TASK-060 MUSA retrieval MCP wrapper complete — 2026-11-21

[TASK-060](tasks/TASK-060-musa-retrieval-mcp.md) ([Issue #128](https://github.com/valeesGB/MUSA/issues/128))
completed Milestone 2 of [RM-008](roadmaps/RM-008-reaper-mcp-integration.md).
Implemented read-only `musa-mcp` stdio server (`src/musa/mcp/`), optional
`mcp>=1.0.0,<2.0.0` extra in `pyproject.toml`, and offline unit + stdio protocol
tests (`tests/test_mcp_server.py`). Verification (`4/4` MCP tests, `344/344`
full suite) is recorded in [2026-11-21 MUSA retrieval MCP verification](experiments/2026-11-21-musa-retrieval-mcp.md).
[PR #136](https://github.com/valeesGB/MUSA/pull/136) is open for review against `main`, unmerged;
issue #128 stays open until merge.
Next for RM-008: [TASK-061](tasks/TASK-061-reaper-mcp-integration.md) ([Issue #129](https://github.com/valeesGB/MUSA/issues/129)).

## TASK-059 REAPER MCP audit and design freeze complete — 2026-11-21

[TASK-059](tasks/TASK-059-reaper-mcp-audit.md) ([Issue #127](https://github.com/valeesGB/MUSA/issues/127))
completed Milestone 1 of [RM-008](roadmaps/RM-008-reaper-mcp-integration.md).
Audited three Lua-bridge servers plus reference `reapy` and OSC servers, running
live macOS Apple Silicon REAPER 7.84 sandbox checks on `xDarkzx/Reaper-MCP`
(`525b62ca`) and `TwelveTake-Studios/reaper-mcp` (`3718e015`). Froze
`xDarkzx/Reaper-MCP` `v0.8.3` (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`,
Apache-2.0) with an 18-tool `musa-v1` allowlist profile and the MUSA–REAPER
interface contract in [REAPER MCP integration design v1](design/reaper-mcp-integration-v1.md);
measured evidence lives in [2026-11-21 REAPER MCP audit](experiments/2026-11-21-reaper-mcp-audit.md).
[PR #133](https://github.com/valeesGB/MUSA/pull/133) is open for review against `main`, unmerged;
issue #127 stays open until merge.
Next for RM-008: [TASK-060](tasks/TASK-060-musa-retrieval-mcp.md) ([Issue #128](https://github.com/valeesGB/MUSA/issues/128)).

## RM-007 partial-attribute diagnostic replay verified — 2026-11-21

[TASK-063](tasks/TASK-063-controlled-synthetic-partial-diagnostics.md)
([Issue #139](https://github.com/valeesGB/MUSA/issues/139), [PR #140](https://github.com/valeesGB/MUSA/pull/140))
added reproducible artifact-only partial-attribute `Hit@1/5/10` diagnostics and
`partial-attributes.png` to the [RM-007 retrieval report](experiments/2026-11-21-rm007-controlled-synthetic-retrieval.md)
without rerunning inference (all five `.json.gz` ranking digests unchanged;
updated `metrics.json` SHA-256 `1ebefcec6a6720fd787bd649c27e922596c3d083db69e39dd3a75adfe682b7ba`).
At `k = 10`, CLAP reaches `100.00%` on `instrument + form` and `90.40%` on
exact dry profile vs. `56.80%` exact conjunctive match; at `k = 1`, MuQ-MuLan
and CLaMP 3 lead loop tempo/groove (`83.08%`/`67.69%` and `70.77%`/`64.62%`)
but collapse on one-shot pitch/voice (`6.67%`/`5.00%`).

## RM-007 retrieval verified — 2026-11-21

[TASK-058](tasks/TASK-058-controlled-synthetic-retrieval.md) scored all 250
held-out clips across all 125 canonical prompts with CLAP, MuQ-MuLan Large, and
CLaMP 3 SAAS on RTX 4070 (`valerio-ws`) plus seeded random and exact-recipe
references ([PR #135](https://github.com/valeesGB/MUSA/pull/135)). **CLAP** led
overall (`Hit@1=16.00%`, `Hit@5=40.00%`, `Hit@10=56.80%`, `Recall@10=49.60%`,
`Full AP=28.76%`, `Effect-only AP=62.11%`, `48.80%` 5-way same-seed win credit),
ahead of **MuQ-MuLan Large** (`Hit@10=36.00%`, `Full AP=15.46%`, `Effect-only AP=41.54%`)
and **CLaMP 3 SAAS** (`Hit@10=26.40%`, `Full AP=11.27%`, `Effect-only AP=43.89%`).
The [experiment record](experiments/2026-11-21-rm007-controlled-synthetic-retrieval.md)
and [published rankings](experiments/artifacts/controlled-synthetic-v1-retrieval/)
pass artifact-only replay and checksum verification without inference or WAVs.
All RM-007 milestones M1–M3 are verified; PRs [#132](https://github.com/valeesGB/MUSA/pull/132),
[#134](https://github.com/valeesGB/MUSA/pull/134), and [#135](https://github.com/valeesGB/MUSA/pull/135)
are open for review.

## RM-007 corpus rendered and audited — 2026-11-21

[TASK-057](tasks/TASK-057-controlled-synthetic-corpus.md) rendered and audited
all 375 controlled synthetic clips (`125` dev, `250` held out; `5.02 s` CPU
wall time; `227 MiB` local WAVs kept outside Git). All blocking audit gates
cleared (`eligible_for_scoring: true`, `0` collisions, `dev_rerender_verified: true`,
`effect_fixtures_verified: true`) in [PR #134](https://github.com/valeesGB/MUSA/pull/134).
See [corpus audit](experiments/2026-11-21-rm007-controlled-synthetic-corpus.md).
Next: [TASK-058](tasks/TASK-058-controlled-synthetic-retrieval.md).

## RM-007 protocol frozen — 2026-11-21

[RM-007](roadmaps/RM-007-controlled-synthetic-retrieval.md) ([Issue #116](https://github.com/valeesGB/MUSA/issues/116))
has verified frozen inputs for 25 dry profiles, 125 canonical prompt/recipe
conditions, 375 scheduled CPU render attempts (`125` development seed `300`,
`250` held-out seeds `301`/`302`), and 125 queries (`2` held-out matches and
`10` matched-profile effect-only candidates each). [TASK-056](tasks/TASK-056-controlled-synthetic-protocol.md)
records receipt SHA-256 `f6ad445d5bc003c6415be323c7251072d9b30e84d330ad29075dd5559d54a4b6`
in [PR #132](https://github.com/valeesGB/MUSA/pull/132) (open against `main`,
branch `dev/rm-007-task-056-protocol`). Next: [TASK-057](tasks/TASK-057-controlled-synthetic-corpus.md)
to render and audit the 375-clip corpus.

## RM-008 REAPER MCP planning registered — 2026-11-20

Registered draft [RM-008](roadmaps/RM-008-reaper-mcp-integration.md)
([Tracker #126](https://github.com/valeesGB/MUSA/issues/126)) with an upfront
trade-off analysis comparing reuse of an existing Lua-bridge REAPER MCP server
versus building a custom bridge, decomposed into four todo tasks
([TASK-059](tasks/TASK-059-reaper-mcp-audit.md) / [#127](https://github.com/valeesGB/MUSA/issues/127),
[TASK-060](tasks/TASK-060-musa-retrieval-mcp.md) / [#128](https://github.com/valeesGB/MUSA/issues/128),
[TASK-061](tasks/TASK-061-reaper-mcp-integration.md) / [#129](https://github.com/valeesGB/MUSA/issues/129),
[TASK-062](tasks/TASK-062-reaper-case-study.md) / [#130](https://github.com/valeesGB/MUSA/issues/130)).
`TASK-056`–`TASK-058` belong to [RM-007](roadmaps/RM-007-controlled-synthetic-retrieval.md).
Documentation-only planning change ([PR #131](https://github.com/valeesGB/MUSA/pull/131),
open for review against `main`, unmerged); no implementation, MCP selection, or
DAW verification has been executed yet. Next for RM-008: [TASK-059](tasks/TASK-059-reaper-mcp-audit.md)
once authorized.

## RM-006 retrieval verified — 2026-11-19

[TASK-055](tasks/TASK-055-instrument-effect-retrieval.md) scored 640 held-out
clips for each of 64 queries with three models and two references. CLAP led
within-instrument AP at 33.46%. The [experiment](experiments/2026-11-19-rm006-instrument-effect-retrieval.md)
reports full-ranking AP and plots hit rate, precision, and recall by retrieval
depth for joint queries and instrument-only controls. The checksummed results replay without inference. [PR #123](https://github.com/valeesGB/MUSA/pull/123) merged into the RM-006 development branch. Main integration is tracked in [integration PR #125](https://github.com/valeesGB/MUSA/pull/125).

## RM-006 protocol frozen — 2026-11-19

[RM-006](roadmaps/RM-006-instrument-effect-retrieval.md) has verified frozen inputs for 800 attempts and 64 queries. [TASK-053](tasks/TASK-053-instrument-effect-protocol.md) records the receipt. [PR #121](https://github.com/valeesGB/MUSA/pull/121) merged into the RM-006 development branch.

## RM-006 corpus audited — 2026-11-19

[TASK-054](tasks/TASK-054-instrument-effect-corpus.md) verified all 800 WAV and
PCM hashes. The [corpus audit](experiments/2026-11-19-rm006-instrument-effect-corpus.md)
cleared all 640 held-out clips for retrieval. WAVs are stored locally.
[PR #122](https://github.com/valeesGB/MUSA/pull/122) merged into the RM-006 development branch.

## RM-005 expanded rerun verified — 2026-11-18

[TASK-052](tasks/TASK-052-rm005-expanded-retrieval.md) added 64 clips and
reran all six methods on 128 held-out clips. The [recorded experiment](experiments/2026-11-18-rm005-expanded-retrieval.md)
includes full-ranking AP, a Hit@k, precision@k, and recall@k plot, and
checksummed rankings with portable replay. [PR #124](https://github.com/valeesGB/MUSA/pull/124) adds the plot.
[PR #115](https://github.com/valeesGB/MUSA/pull/115) is the integration record for the expanded run and its prerequisites.

## RM-005 retrieval alternatives verified — 2026-11-18

[TASK-051](tasks/TASK-051-rm005-retrieval-alternatives.md) completed all three
model runs. CLaMP 3 led free-text precision@5 and CLAP led free-text macro
AP. PANNs used fixed AudioSet tags. The [experiment record](experiments/2026-11-18-rm005-retrieval-alternatives.md)
covers the acoustic drum kit results, checksummed replay and prompt-intent
limits. [PR #114](https://github.com/valeesGB/MUSA/pull/114) is open against main. Its review
depends on [integration PR #113](https://github.com/valeesGB/MUSA/pull/113).

## RM-005 pilot complete, integration in review — 2026-11-18

The [roadmap](roadmaps/RM-005-single-instrument-generated-retrieval.md) records
96 usable clips, 64 held-out candidates and checksummed retrieval evidence.
CLAP achieved 0.95 macro precision@5 and 0.296875 macro recall@5 for prompt
targets. The approved assessor gate was unsupported for all four classes.
Full-suite verification passed with 318 tests and two existing warnings.

[Transition #107](https://github.com/valeesGB/MUSA/pull/107),
[protocol #108](https://github.com/valeesGB/MUSA/pull/108),
[contracts #109](https://github.com/valeesGB/MUSA/pull/109),
[generation #110](https://github.com/valeesGB/MUSA/pull/110),
[assessment #111](https://github.com/valeesGB/MUSA/pull/111), and
[retrieval #112](https://github.com/valeesGB/MUSA/pull/112) are open against main.
[Integration PR #113](https://github.com/valeesGB/MUSA/pull/113) tracks final review.
The [RM-004 retirement archive](archive/2026-11-18-rm-004-retirement.md) preserves
earlier evidence.

## RM-003 integration authorized — 2026-11-10

M1–M6 are complete; all task PRs through #84 are merged into the roadmap branch.
Final main integration is underway. TASK-039/#85 is cancelled at the user’s request.
A separate automatic-only evaluation roadmap is next; no human listening.
Earlier review-state snapshots below are historical.

## TASK-034 expanded local release complete — 2026-11-09

[Recorded evidence](experiments/2026-11-09-expanded-release.md): 192/192 usable
outputs, exactly 48 preserved and 144 new, with complete duration/BPM/role/timbre
coverage. 96 matched template pairs and 48 four-seed groups retain descriptive
comparisons. The local package `data/releases/generated-192-v1/` passes checksums,
PCM/import checks, saved-evidence replay, source preservation and relocation.
All 316 tests and whitespace/original-freeze checks pass. No musical-accuracy
claim or audio upload. [PR #84](https://github.com/valeesGB/MUSA/pull/84) is open/unmerged against
`roadmap/rm-003-generated-audio`; #64 stays open until merge.
Earlier status snapshots below are historical where superseded.

## TASK-038 prompt labels and descriptive coherence complete — 2026-11-09

[Recorded evidence](experiments/2026-11-09-prompt-coherence.md) reconciles all 48
attempts with prompt-derived labels, duration/BPM deviations and role/timbre scores,
ranks, ties and margins. All four characteristics have complete evidence coverage;
no thresholds or overall musical-quality pass. Timbre scoring is feasible with the
pinned CPU CLAP encoder. Repeated exports are byte-identical and source files
unchanged; all 310 tests pass. Original abstentions and null receipts remain intact.
TASK-037 PR #81 is merged; #82 reactivated. [PR #83](https://github.com/valeesGB/MUSA/pull/83) is merged
into the roadmap integration branch with user approval; #82 is closed. TASK-034 release is next. Earlier planning/status snapshots below are historical.

## RM-003 scope cleanup assigned to TASK-038/#82 — 2026-11-09

The [roadmap](roadmaps/RM-003-synthetic-audio-benchmark.md) now explicitly moves
listening/annotation review, classifier accuracy/calibration, label promotion and
key estimation outside the active path. Existing acoustic descriptors are optional.
Reuse the completed integrity audit. [TASK-038/#82](tasks/TASK-038-prompt-coherence.md)
owns this simplification in the report flow, coherence implementation and a bounded
existing-encoder timbre-check feasibility assessment; then TASK-034 releases results.
Historical code/evidence is preserved. Planning cleanup only; implementation remains todo.
[PR #81](https://github.com/valeesGB/MUSA/pull/81) remains open/unmerged.

## RM-003 repurposed for prompt labels and audio coherence — 2026-11-09

The [roadmap](roadmaps/RM-003-synthetic-audio-benchmark.md) now targets generation
with prompt-derived labels and automatic audio–prompt coherence. TASK-037 technical
acceptance stands; M5 awaits new [TASK-038](tasks/TASK-038-prompt-coherence.md)
([#82](https://github.com/valeesGB/MUSA/issues/82), todo), then TASK-034 release. Planning only: no new coherence results or numeric
tolerances adopted. No human acquisition gate. [PR #81](https://github.com/valeesGB/MUSA/pull/81)
remains open/unmerged against the roadmap branch and includes this scope update.

## Historical status snapshots

Earlier scope/next-action statements below are superseded by the current roadmap.

## TASK-037 automatic assessment complete — 2026-11-09

[Amendment v1](evaluation/generated-automatic-assessment-v1.md) replaces independent
acquisition gates for M5/M6. The [recorded assessment](experiments/2026-11-09-generated-assessment.md)
reconciles all 48 attempts with deterministic checksummed exports and unchanged
source evidence. Musical accuracy remains unassessed; independent receipts null.
TASK-037 [PR #81](https://github.com/valeesGB/MUSA/pull/81) open/unmerged; #70 remains open until merge. Next TASK-034 release.
Earlier acquisition/resource requirements below are superseded for this delivery.


## TASK-035 blinded preparation complete — 2026-11-09

Prepared and verified a private offline census package for all 48 usable originals;
no listener responses were acquired. The [package design](design/generated-listening-v1.md)
and [verification record](experiments/2026-11-09-listening-preparation.md) cover
opaque randomized IDs, byte-identical WAVs, response conversion, resource gating
and synthetic review-import checks. TASK-035/#65 is complete; approved listener
resources and actual annotations remain TASK-037 gates. Next: TASK-037, then
TASK-034 release. [PR #80](https://github.com/valeesGB/MUSA/pull/80) is open for
review against the roadmap branch; #65 remains open until merge.

## TASK-032 collection audited — 2026-11-09

[Collection evidence](experiments/2026-11-09-generated-collection.md) records 48 terminal
outcomes and analysis of every usable original, a manifest-bound audit, zero-call
generation replay, unchanged analysis replay and a checksummed immutable snapshot
outside Git. M4 acceptance complete; semantic dispositions remain unassessed and
independent labels/validation pending. [PR #79](https://github.com/valeesGB/MUSA/pull/79) is open/unmerged against the roadmap
branch; #62 remains open until merge. Next TASK-035/037, then TASK-034 release.

## Completed-issue reconciliation — 2026-11-09

GitHub readback confirms PR #77 and PR #78 merged into
`roadmap/rm-003-generated-audio`. Closed TASK-030/#60 and TASK-031/#61 as
completed at the user’s request. Issues #56, #62, #64, #65 and #70 remain open
for the active roadmap, collection, release and independent labeling/validation.
Earlier review-state snapshots below are historical; final main integration remains pending.

## TASK-031 accepted — 2026-11-09

Generated original analysis, content/configuration cache, immutable descriptor and
prediction records, frozen seven-field transitions and review imports are implemented.
[Verification](experiments/2026-11-09-generated-analysis.md): seven focused and 285
full-suite tests pass; all five existing diagnostics processed with zero failures,
then replayed with five descriptor/five role cache hits and unchanged manifests.
Twenty measurement fields and fifteen unresolved fields; no independent annotations
or classifier validity claimed. Primary 48-attempt collection, generation audio,
frozen protocol and production retrieval unchanged. M3 complete; TASK-032 next.
Independent resources/acquisition/validation remain TASK-035/037. PR #77 is merged;
[TASK-031 PR #78](https://github.com/valeesGB/MUSA/pull/78) targets the roadmap branch, open and unmerged; #61 stays open.

## TASK-030 accepted — 2026-11-09

Authorized Hugging Face access now works. Pinned source/checkpoint/license and
isolated runtime checks passed; five real diagnostic outputs are usable ten-second
stereo FLOAT WAV. [Verification](experiments/2026-11-09-audio-generation.md) and
[machine report](experiments/artifacts/generated-smoke-v1/report.json) record exact
hashes, timings, GPU memory and identical repeated-seed decoded PCM (container
PEAK timestamps differ). Completed-ID replay makes zero generator calls; copied
bundles pass importer/PCM checks. Full suite passes 278 tests.

TASK-030 is done; [PR #77](https://github.com/valeesGB/MUSA/pull/77) is unmerged
against the roadmap branch, ready for review after this evidence update. #60 stays
open until merge. Next: TASK-031 measurements/predictions; full collection remains
TASK-032. Primary bundle still has all 48 attempts scheduled, no audio. Frozen
protocol/FSLD artifacts unchanged; independent labels/validation remain pending.
PR #75 merged; PR #76 remains separate and unmerged.

## PR #76 conflict resolution — 2026-11-09

Integrated the roadmap branch including merged PR #75 into
[PR #76](https://github.com/valeesGB/MUSA/pull/76). Preserve the merged record-bundle
API and isolate the additional inventory models in `inventory_models.py`; both
validators remain available. PR #76 remains open and unmerged. Verification is
recorded in the [inventory experiment](experiments/2026-11-09-generated-contracts.md).

## TASK-029 contracts complete — 2026-11-09

Standalone generated-data contracts, checksummed inventory IO, schemas, fixtures
and offline validation are implemented. [Verification](experiments/2026-11-09-generated-contracts.md)
records software checks; frozen plan/protocol and existing FSLD artifacts remain
unchanged. M2 is complete; next TASK-030/031 pipelines. Generator configuration
and annotation resources remain deferred to their owners; no generation, acquired
annotations or classifier validation occurred.
[PR #76](https://github.com/valeesGB/MUSA/pull/76) targets the roadmap branch;
open for review, unmerged. Issue #59 remains open.

## RM-003 branch integration — 2026-11-09

Work now integrates into `roadmap/rm-003-generated-audio`; future RM-003 task
PRs target that branch. `main` was reset to the pre-implementation base
`3a6f519892b1eee3aff4a822abcf2eb88ffcaafa` at the user’s request; TASK-036
implementation remains preserved on the roadmap branch.
[PR #74](https://github.com/valeesGB/MUSA/pull/74) merged into the roadmap branch;
#58 is closed. Frozen-plan validation passes (48 attempts, 24 families; receipt
hashes unchanged). Next: TASK-029/#59. Final integration into main requires a
separate roadmap PR. Earlier main/review-state snapshots below are historical.

## TASK-028 finalized — 2026-11-09

[Protocol v1](evaluation/generated-audio-protocol-v1.md) and its 48-attempt plan
are frozen with a checksummed receipt at the user's request. Twelve attempts per
role, 24 two-seed families, 10-second duration, tempos/timbres and descriptive
analysis rules are fixed. [PR #74](https://github.com/valeesGB/MUSA/pull/74) is open
for review, unmerged; #58 remains open until merge. Protocol acceptance is complete.
[Verification](experiments/2026-11-09-generation-protocol-finalization.md) records
hash/inventory checks and 189 passing tests. No generation or labeling occurred.

Next: TASK-029/#59 source-aware contracts. TASK-030 must pin generator/resources
before execution. Unconfirmed independent labeling resources are explicitly deferred
to TASK-035/037's pre-acquisition addendum; validation and M5/M6 remain pending,
with null labels/receipts rather than invented evidence.

## TASK-036 implementation — 2026-11-09

Experimental CLAP role sidecar implemented on `issue-69-role-interface`:
[verification](experiments/2026-11-09-screening-interface.md). Eight focused tests,
189 total tests pass; eight real proxy clips produce finite scores, all abstained,
and identical manifest replay with eight cache hits. Software acceptance is complete;
[PR #73](https://github.com/valeesGB/MUSA/pull/73) merged on 2026-11-09; issue #69 is closed. No classifier accuracy or production
promotion is claimed. Next in dependency order: TASK-028 protocol, then TASK-029
contracts and TASK-030/031 pipelines, followed by TASK-037 generated-audio validation; key is explicitly unsupported.

## Earlier project snapshots

## RM-002 retirement reconciled — 2026-11-09

[PR #67](https://github.com/valeesGB/MUSA/pull/67), merged 2026-11-09, records RM-002 retirement and
preserved branch cleanup. Its obsolete RM-003 edits were removed; the generated-
sample roadmap and TASK-027–037 rows match current main. RM-002 evidence remains
on its preservation branch, without importing its implementation. Earlier RM-002
planning summaries below are historical; no further judge work is scheduled.

[PR #68](https://github.com/valeesGB/MUSA/pull/68) is closed without merge, with its exact head preserved on
`archive/classifier-research-pr-68-2026-11-09`; implementation and experiments
remain outside main. No current RM-003 milestone is completed by this cleanup. GitHub readback confirms
#67 merged and #68 closed with null mergedAt; archive head matches `14d6adf`
exactly and is not an ancestor of main. Documentation checks and 393 local links
pass; no implementation, benchmark, dependency or manuscript change was merged.

## RM-003 current generated-sample plan — 2026-11-09

The active [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) delivers generation,
labeling and validation of artificial samples. Default M1 is TASK-036 interfaces;
TASK-037 validates generated audio and finalizes labels; TASK-034 releases the
collection. Active tasks are todo. TASK-027 is retired from active planning and
TASK-033 is cancelled. No experiment acceptance is claimed by this adoption.

Adopted on main via [PR #72](https://github.com/valeesGB/MUSA/pull/72), merged
2026-11-09. Superseded mixed-scope PR #71 is closed without merge. GitHub issue
links now target main. The merged diff contains only docs/; PR #68 commits are
not ancestors of main. Markdown-link and diff checks passed.

This main-based documentation change excludes PR #68 implementation, evidence and
experimental artifacts. PR #68 is closed/unmerged; its branch and archive are preserved. GitHub tracker #56 and
milestones reflect the current plan; #69/#70 own the new tasks. Next: TASK-036.

## Synthetic benchmark planning — 2026-11-07

Registered draft [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md), nine todo task records
TASK-027–035, [tracker #56](https://github.com/valeesGB/MUSA/issues/56), nine task issues and six open
milestones. Documentation branch `docs/rm-003-synthetic-benchmark` starts directly
from main `29add68`; no implementation prerequisites are included in this PR.
Later FIGMA integration may require [PR #55](https://github.com/valeesGB/MUSA/pull/55) and its unmerged chain.
TASK-023–026 IDs are reserved with links to their existing branch records.
Main's older RM-002 progress below is a branch snapshot; preserve the newer
branch evidence and final gates when integrating. No downloads, generated audio,
inference, retrieval experiments, participant data or manuscript changes here.

Publication: [PR #66](https://github.com/valeesGB/MUSA/pull/66) (open for review, unmerged) against main. Planning checks passed: unique IDs, complete
registries, acyclic reciprocal dependencies, local Markdown targets, exact
local/GitHub deliverable/checklist parity and `git diff --check`. Live readback
confirms ten open unassigned issues, correct labels and milestone assignments,
six open milestones without due dates, and no milestone on the tracker. Published
documentation readback is included in final delivery verification. No application
tests or thesis build needed for this documentation-only change; no publication blocker.
Next for RM-003: review draft, then TASK-027 classifier feasibility when execution
is requested. No implementation acceptance has been met. Proposed settings and
unresolved feasibility/compatibility remain in the roadmap.

## State

Updated 2026-11-07. The [knowledge base](README.md) now groups design, datasets,
sources, evaluation, experiments and manuscript planning by purpose. Original
[status](archive/2026-11-05-status-log.md) and
[decision](archive/2026-11-05-decisions-log.md) logs remain accessible as history.

Ingestion and the offline catalog/annotation audit are implemented. The
[audit run](experiments/2026-11-05-fsld-catalog-audit.md) measures 400 proxy and
9,486 full rows, 2,936 human-annotated sounds, seven full-library duplicate-byte
pairs and ten proxy/full role differences. Separate key corrections affect
206 proxy and 1,132 full rows. Per-field eligibility and exclusions are exported;
these are annotation-based checks, not independent musical validation.

[RM-001](roadmaps/RM-001-multimodal-retrieval.md) is completed; all milestones M1 through M5 are met with passing tests and verified artifacts. The previous manuscript build report was 32 pages; this work changed no LaTeX and did not rebuild the PDF.

The separate [RM-002](roadmaps/RM-002-audio-language-judges.md) is registered as
draft with TASK-015–TASK-022 todo. It plans local, hosted and caption-based judges,
blinded top-5 pools, reliability controls and a frozen retrieval study. No judge
implementation or evaluation has started. Matched human observations are required
for agreement claims; the completed listening interface does not establish their
availability. TASK-015's survey is next.

## Completed

- 2026-11-06: Transferred the existing environment-management changes from
  `issue-26-listening-interface` onto current main: uv agent instructions,
  `uv.lock`, web dependencies in `requirements/clap.lock`, and pytest's repository-root
  import path. `uv lock --check --offline` and `uv run --no-sync pytest tests -q`
  pass (181 tests, two warnings); `git diff --check` is clean. No application
  implementation or evaluation settings changed. Delivery:
  [PR #41](https://github.com/valeesGB/MUSA/pull/41); user requested merge into
  main and a synchronized local main checkout.

- 2026-11-06: Registered draft [RM-002](roadmaps/RM-002-audio-language-judges.md),
  eight todo task records ([TASK-015–TASK-022](tasks/index.md)),
  [tracker #31](https://github.com/valeesGB/MUSA/issues/31), task issues #32–#39
  and five milestones. Added four [seed source summaries](literature/index.md).
  [Documentation PR #40](https://github.com/valeesGB/MUSA/pull/40) is open for review
  against main, unmerged, on `docs/rm-002-audio-language-judges` (planning commit
  `79e7d3c`). Planning verification passed:
  unique IDs, dependency graph, reciprocal links, eight exact acceptance/deliverable
  pairs, local Markdown targets and `git diff --check`. GitHub readback confirms
  nine open unassigned issues with requested labels/milestones and no due dates.
  No evaluation implementation or research result is implied.

- [TASK-014](tasks/TASK-014-human-listening-interface.md): [double-blind human listening interface and protocol](tasks/TASK-014-human-listening-interface.md)
  implemented via FastAPI and static web frontend (`src/musa/evaluation/web/`). Pre-computed 25-trial listening suite (`benchmarks/v1/listening_queries.json`, `benchmarks/v1/listening_trials.json`) comparing Configuration D (multimodal hybrid), Baseline B (metadata-only, ID-ordered), and Configuration A (unconstrained text-only). Includes byte-range HTTP 206 audio streaming, randomized blinding, atomic session logging, and repeatable analysis script (`scripts/analyze_listening_results.py`). All 181 unit/integration tests pass. Linked to [Issue #26](https://github.com/valeesGB/MUSA/issues/26); [PR #27](https://github.com/valeesGB/MUSA/pull/27) merged on 2026-11-06; issue #26 is closed.

- [TASK-013](tasks/TASK-013-retrieval-report.md): [reproducibility instructions and final report](design/retrieval-reproduction-v1.md)
  cover end-to-end extraction, GPU transfer, import verification, indexing, querying,
  and frozen evaluation at both proxy and full scales. All five milestones (M1–M5)
  and overall completion criteria are assessed against evidence. [PR #25](https://github.com/valeesGB/MUSA/pull/25)
  is open for review against `main`, unmerged; issue #13 remains open.

- [TASK-012](tasks/TASK-012-full-library-evaluation.md): [full-library extraction and frozen evaluation](experiments/2026-11-05-full-library-evaluation.md)
  completes all five ablations on the audited 9,486-loop library, preflighted and validated
  with 175 passing tests. Zero-frame source file `fsld:395035` retains explicit failure
  accounting in descriptors and embeddings. Strict configurations (B, D, D-no-BM25)
  achieve 100% returned compliance (49/49 slots) and 2/2 expected-empty control accuracy.
  [PR #24](https://github.com/valeesGB/MUSA/pull/24) is open for review against `main`,
  unmerged; issue #12 remains open. TASK-013 reproducibility report is next.

- [TASK-011](tasks/TASK-011-proxy-evaluation.md): [frozen real-CLAP proxy evaluation](experiments/2026-11-05-proxy-evaluation.md)
  completes all five ablations on 400 loops, 70 consistent outcomes and 2,450 timed
  retrieval samples with zero failures. All 175 tests pass. Original-request
  joint compliance at k=5 is A 13/60, B 42/60, C 36/60, D 42/60 and D-no-BM25 42/60;
  [PR #23](https://github.com/valeesGB/MUSA/pull/23) is open for review, unmerged;
  issue #11 remains open until merge. Fixed denominators retain empty/absent slots. Annotation checks remain descriptive,
  not independent validity or semantic relevance. Full scaling is frozen; TASK-012 next.
- [TASK-009](tasks/TASK-009-engine-cli.md): reusable strict Python engine and JSON
  CLI verified with 161 tests and real 400-loop CPU examples. [Evidence](experiments/2026-11-05-engine-cli.md)
  records exact Python/CLI Response equality, strict constrained retrieval and
  impossible-query diagnostics. [PR #22](https://github.com/valeesGB/MUSA/pull/22)
  is open for review against `main`, unmerged; issue #9 remains open.
  TASK-011 evaluation is next; no relevance claim.


- [TASK-008](tasks/TASK-008-bm25-fusion.md): exact catalog BM25 and complete
  eligible equal-weight RRF ranks; [verification](experiments/2026-11-05-bm25-fusion.md)
  records 158 passing tests and deterministic real-proxy traces. TASK-009 next.
  [PR #21](https://github.com/valeesGB/MUSA/pull/21) is open for review, unmerged;
  issue #8 remains open until merge.
  No semantic-quality or benchmark-performance claim.

- [TASK-007](tasks/TASK-007-strict-filters.md): strict catalog/acoustic eligibility
  with annotated-first tempo, explicit half/double, exact keys and complete
  diagnostics. [Evidence](experiments/2026-11-05-strict-filters.md): 147 tests pass;
  read-only 400-row proxy checks and impossible requests pass. Ranking integration
  remains TASK-008/009; no musical-quality claim.
  [PR #29](https://github.com/valeesGB/MUSA/pull/29) is open for review, unmerged;
  issue #7 remains open until merge.

- [TASK-006](tasks/TASK-006-dense-retrieval.md): resumable frozen CLAP extraction
  and exact cosine search. [Evidence](experiments/2026-11-05-dense-retrieval.md):
  134 tests, complete 400×512 proxy matrix, zero failures, interrupted resume,
  400 final cache hits, copied CPU encoder/query agreement and deterministic paths/scores.
  [PR #20](https://github.com/valeesGB/MUSA/pull/20) is open for review against
  `main`, unmerged; issue #6 remains open until merge.
  No semantic-quality or full-library result.

- [TASK-010](tasks/TASK-010-benchmark-protocol.md): benchmark v1 frozen with
  separate 14-request development/evaluation sets, executable A–D/D-no-BM25
  policies, conservative annotation metrics and cold/warm timing procedures.
  [Verification](experiments/2026-11-05-benchmark-freeze.md): 136 tests pass;
  all category/schema/hash checks pass. No retrieval evaluation or perceived
  relevance result. [PR #19](https://github.com/valeesGB/MUSA/pull/19) merged into `main`.


- [TASK-005](tasks/TASK-005-clap-validation.md): pinned CLAP encoder settings
  adopted after [GPU acceptance](experiments/2026-11-05-clap-gpu-validation.md).
  Both RTX A6000 GPUs pass allocation/computation; two GPU exports agree exactly;
  separate-process and copied-bundle CPU query checks pass (maximum CPU/GPU
  difference `1.30385160446167e-07`). All 127 tests pass; manifests preserve identity.
  [PR #17](https://github.com/valeesGB/MUSA/pull/17) is open for review against
  `main`, unmerged; issue #5 remains open until merge. TASK-006 extraction/retrieval
  is next; no semantic-quality or retrieval-performance claim.

- [TASK-004](tasks/TASK-004-acoustic-descriptors.md): CPU descriptor extraction,
  validated chroma extension, hash/config cache and batch CLI. [Evidence](experiments/2026-11-05-acoustic-descriptors.md):
  104 tests; two valid, identical 400-row proxy artifacts; zero field failures;
  400 computations then 400 cache hits; all source hashes preserved.
  [PR #16](https://github.com/valeesGB/MUSA/pull/16) is open for review against `main`,
  with `Closes #4`; issue #4 remains open pending merge.
  No musical accuracy or retrieval performance claim.

- [TASK-003](tasks/TASK-003-retrieval-contracts.md): versioned strict query/result/
  artifact contracts, audited catalog adapter, documented identity/defaults and
  fixtures. [Verification](experiments/2026-11-05-retrieval-contracts.md): 92 tests;
  9,486 canonical samples; all 9,886 audio copies match hashes. Ten catalog role
  differences and seven distinct-source byte-duplicate pairs are preserved.
  [PR #15](https://github.com/valeesGB/MUSA/pull/15) merged into `main` on 2026-11-05; issue #3 is closed.
  No extraction, ranking or retrieval performance claim.

- Adopted the user-requested [issue delivery workflow](../AGENTS.md#resolving-github-issues):
  verified changes are committed and pushed on a dedicated branch, then delivered
  through a PR linked to the issue. Issue closure follows merge; merging requires
  a user request. TASK-001 is published in
  [PR #14](https://github.com/valeesGB/MUSA/pull/14), merged on 2026-11-05; issue #2 is closed.

- [TASK-001](tasks/TASK-001-catalog-audit.md): implemented reusable offline audit,
  identity/provenance/eligibility tables and separate formatting corrections.
  [Acceptance evidence](experiments/2026-11-05-fsld-catalog-audit.md#acceptance-and-verification-evidence)
  links measured counts, preservation checks, 35 passing tests and two identical
  local audit bundles. All six criteria are met. [PR #14](https://github.com/valeesGB/MUSA/pull/14) is merged.

- Inspected the live open issue list and ingestion code, and saved a detailed
  [resolution plan for the first actionable issue #2](tasks/TASK-001-catalog-audit.md#detailed-resolution-plan--2026-11-05).
  The original planning inspection supplied no acceptance evidence. Its execution
  is now recorded in the [audit experiment](experiments/2026-11-05-fsld-catalog-audit.md).

- Added scoped labels to all thirteen RM-001 issues and assigned twelve task
  issues to the roadmap's five GitHub milestones. API readback verified saved
  labels/assignments, unchanged task bodies/states/assignees and no due dates.
  See [roadmap organization](roadmaps/RM-001-multimodal-retrieval.md#github-labels-and-milestones).
  RM-001 remains draft; task acceptance is still pending.

- Decomposed draft RM-001 into [tracking issue #1](https://github.com/valeesGB/MUSA/issues/1)
  and twelve task issues linked in the [roadmap](roadmaps/RM-001-multimodal-retrieval.md)
  and [task registry](tasks/index.md). Preserved TASK-001, left completed TASK-002
  unchanged, and allocated TASK-003–TASK-013. All implementation tasks remain
  `todo`, with unchecked acceptance criteria; RM-001 remains `draft`.
- GitHub CLI verified `valeesGB/MUSA` and an empty issue list before creation.
  Connector access returned 404/422. The local origin still names `bsc-thesis`
  despite the earlier rename entry below; canonical GitHub identity is MUSA.
  New local records require commit/push before GitHub blob links resolve.
- Decomposition checks passed: issue/task acceptance parity, reciprocal links,
  dependency consistency, permanent ID uniqueness, five-milestone coverage,
  local Markdown targets and `git diff --check`. Evidence is recorded in RM-001;
  no implementation acceptance or research result is implied.

- Renamed GitHub repository from `valeesGB/bsc-thesis` to `valeesGB/MUSA` and updated the local `origin` remote.
- Updated the root [README](../README.md) to present MUSA with its existing logo,
  current retrieval scope, implementation state, setup, and documentation links.
  Composition and REAPER integration remain explicitly deferred; no code or
  manuscript sources changed.

- Repository cleanup (2026-11-05): removed unused methodology/results/appendix
  scaffolds, empty bibliography, duplicate figure logos and duplicate font tree.
  Font files now share the thesis root for both engine branches. Corrected README
  assembly/bibliography guidance and source documentation's dataset path; removed
  unused configuration and imports. Retained the historical abstract PDF pending
  a reproducible standalone export workflow. All six Python tests pass.
  `make thesis` converted icons but could not build: `latexmk` is unavailable.
- Reorganized documentation and added question-based navigation, section indexes,
  state labels, source summaries and memory templates. See
  [TASK-002](tasks/TASK-002-docs-knowledge-base.md) and the
  [migration/verification record](experiments/2026-11-05-docs-reorganization.md).
- Prior dataset restoration and structured planning are recorded in the
  [download evidence](experiments/2026-11-05-fsld-download.md) and
  [historical status log](archive/2026-11-05-status-log.md).

## Active issue execution

Live GitHub readback on 2026-11-06 finds RM-001's tracker/task issues and TASK-014
issue #26 closed. TASK-014's [PR #27](https://github.com/valeesGB/MUSA/pull/27)
is merged into main. Earlier review-state entries above are historical snapshots.
RM-002 is planning only; its issues remain open and implementation is unstarted.

## Next actions

1. Begin [TASK-015](tasks/TASK-015-judge-survey.md): compare judge approaches and
   extend the verified seed literature before freezing RM-002's protocol in TASK-016.
2. Audit real human-data availability in TASK-017; TASK-014 is implemented and
   merged, but its current trials contain top-1 per system and do not label top-5 pools.
3. Confirm open research questions and university requirements in context;
   align the [writing proposal](manuscript/outline.md) when manuscript work resumes.

## Blockers and limits

No dataset download or audit blockers. The published 9,455 versus distributed
9,486 discrepancy remains unexplained. Annotation agreement and integrity checks
do not independently establish musical ground truth. Acoustic settings are frozen in [descriptors v1](design/acoustic-descriptors-v1.md); the [CLAP settings](design/clap-candidate-v1.md) are frozen; benchmark v1 is frozen in [the protocol](../benchmarks/v1/protocol.md). No stylistic relevance or retrieval performance claims have
been established by this reorganization.

TASK-010 publication: [PR #19](https://github.com/valeesGB/MUSA/pull/19) is open
against main, unmerged; issue #10 remains open until merge. Branch
`issue-10-benchmark`, implementation commit `8d3d51d`.
