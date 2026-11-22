# TASK-068 · Run end-to-end single-prompt composition case study and reproduction guide

| Field | Value |
| --- | --- |
| ID | TASK-068 |
| Parent roadmap | [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) |
| Status | done |
| Created | 2026-11-22 |
| Updated | 2026-11-22 |
| Dependencies | [TASK-067](TASK-067-compose-cli-and-mcp-wiring.md) |

## Objective

Execute and document a repeatable end-to-end thesis demo case study — single natural-language prompt -> LLM Query Planner -> multimodal CLAP + BM25 hybrid retrieval (400 audited FSLD proxy loops) -> Lightweight Composition Engine (multi-section 8-bar arrangement) -> live macOS REAPER 7.84 sandbox -> natural-language revision swap + impossible-constraint negative control — and publish the clean-machine reproduction guide for Milestone 5 of [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md).

## Prerequisites and constraints

- Completed CLI and MCP wiring ([TASK-067](TASK-067-compose-cli-and-mcp-wiring.md)).
- Local 400-loop FSLD CLAP proxy bundle (`data/processed/clap_proxy_v1/`), pinned CLAP checkpoint (`data/models/clap/music_audioset_epoch_15_esc_90.14.pt`), live OpenAI-compatible LLM endpoint (`MUSA_LLM_*` env vars; never commit keys), and sandboxed macOS REAPER 7.84 with pinned `xDarkzx/Reaper-MCP` (`525b62ca`).
- Sanitize all saved JSON receipts and `.rpp` snapshots (`<MUSA_ROOT>`, `<HOME>`, `<SESSION_DIR>`) and commit zero raw audio or credentials to Git.
- Separate workflow feasibility and deterministic compliance explicitly from perceptual musical quality or human listening claims.

## Implementation steps

1. Implement `scripts/run_composition_case_study.py` driving an initial multi-section arrangement from one natural-language prompt, a natural-language revision step freezing untouched tracks, and an impossible-constraint negative control.
2. Execute the script against the 400-loop CLAP proxy bundle and live sandboxed macOS REAPER 7.84, verifying REAPER readback parity (`position`, `length`, `playrate`, `volume_db`, frozen tracks) and saving sanitized artifacts under `docs/experiments/artifacts/composition-case-study-v1/`.
3. Publish the dated experiment record in `docs/experiments/` and the clean-machine reproduction guide `docs/design/query-planner-composition-reproduction-v1.md`, registering both in their section indexes.

## Deliverables

- Repeatable case study script `scripts/run_composition_case_study.py`.
- Sanitized artifacts under `docs/experiments/artifacts/composition-case-study-v1/` (`arrangement_plan_v*.json`, `retrieval_responses_v*.json`, `composition_timeline_v*.json`, `session_v*_readback.json`, `session_v*.rpp`).
- Dated experiment record in `docs/experiments/` and reproduction guide `docs/design/query-planner-composition-reproduction-v1.md`.

## Acceptance criteria

- [x] Dated experiment record in `docs/experiments/` captures pinned versions/commits, exact commands, saved `ArrangementPlan`, retrieval responses, `CompositionTimeline`, REAPER timeline readbacks, and `.rpp` snapshots for an initial multi-section arrangement and a natural-language revision step.
- [x] Negative-control impossible-constraint check confirms explicit diagnostics and zero REAPER project corruption.
- [x] Reproduction guide (`docs/design/query-planner-composition-reproduction-v1.md`) enables clean-machine replay and explicitly separates workflow feasibility from perceptual musical quality.

## Verification evidence

Implemented `scripts/run_composition_case_study.py`, executed live multimodal CLAP + BM25 + REAPER 7.84 verification over all 400 audited FSLD proxy loops, saved 12 sanitized artifacts under `docs/experiments/artifacts/composition-case-study-v1/`, and published the experiment record and reproduction guide.

- Case study record: [2026-11-22 RM-009 E2E composition case study](../experiments/2026-11-22-query-planner-composition-case-study.md).
- Reproduction guide: [Query planner and lightweight composition engine reproduction guide v1](../design/query-planner-composition-reproduction-v1.md).
- GitHub issue: [Issue #146](https://github.com/valeesGB/MUSA/issues/146) · [PR #152](https://github.com/valeesGB/MUSA/pull/152) (open for review against `main`, unmerged; issue #146 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: Review and merge the RM-009 stacked PRs (`TASK-064`–`TASK-068`) into `main`.

## Related files and memory

- Parent roadmap: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md) ([Tracker #141](https://github.com/valeesGB/MUSA/issues/141))
- GitHub issue: [Issue #146](https://github.com/valeesGB/MUSA/issues/146)
- Prerequisite task: [TASK-067](TASK-067-compose-cli-and-mcp-wiring.md)
- Prior REAPER case study: [2026-11-21 Qualitative MUSA + REAPER MCP case study](../experiments/2026-11-21-reaper-case-study.md)
- Registry: [Task registry](index.md)

## Change history

- 2026-11-22: Created draft task ([Issue #146](https://github.com/valeesGB/MUSA/issues/146)).
