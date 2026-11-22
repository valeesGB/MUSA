# TASK-062 · Run qualitative thesis case study and publish reproduction guide

| Field | Value |
| --- | --- |
| ID | TASK-062 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | done |
| Created | 2026-11-20 |
| Updated | 2026-11-22 |
| Dependencies | [TASK-061](TASK-061-reaper-mcp-integration.md) |

## Objective

Run 1–2 documented qualitative prompt-to-REAPER case studies (including an iterative track swap) and publish a reproducible setup guide and dated evidence record for Milestone 4 of [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md).

## Prerequisites and constraints

- Verified end-to-end MUSA + REAPER MCP workflow from [TASK-061](TASK-061-reaper-mcp-integration.md).
- Keep large raw audio outside Git; store only text artifacts, JSON retrieval receipts, `.rpp` text snapshots or lightweight figures as appropriate.
- State clearly that qualitative workflow demonstrations do not establish perceptual musical quality, stylistic optimality, or human-listening validation.

## Implementation steps

1. Execute 1–2 fixed qualitative production case studies from natural-language request through MUSA hybrid retrieval to an editable multitrack REAPER timeline, followed by at least one listen-and-revise swap of a single track.
2. Save the exact retrieval JSON responses, software/model/MCP commit pins, and REAPER timeline evidence (`.rpp` snapshot and/or screenshots).
3. Publish a dated experiment/demonstration record in `docs/experiments/` registered in `docs/experiments/index.md`, together with a clean reproduction guide documenting setup steps, observed upstream REAPER MCP quirks, and explicit methodological limits.

## Deliverables

- Dated qualitative case-study record in `docs/experiments/` with saved retrieval responses and REAPER timeline artifacts.
- Reproducible setup guide documenting pinned versions, client/bridge setup, and explicit limitations.

## Acceptance criteria

- [x] Dated experiment/demonstration record in `docs/experiments/` captures exact commands, pinned versions/commits, saved `musa-retrieve` / MCP responses, and REAPER timeline artifacts for at least one end-to-end multitrack case study including a revision step.
- [x] Reproduction instructions allow re-running the retrieval-to-REAPER workflow on a clean local setup with REAPER installed.
- [x] Limitations explicitly separate workflow demonstration from perceptual musical quality and note any observed upstream REAPER MCP quirks.

## Verification evidence

Added repeatable case-study runner `scripts/run_reaper_case_study.py`, saved five sanitized text artifacts under `docs/experiments/artifacts/reaper-case-study-v1/` (`retrieval_responses.json`, `session_v1_readback.json`, `session_v2_readback.json`, `session_v1_initial.rpp`, `session_v2_revised.rpp`), and published both:

- Case study record: [2026-11-21 Qualitative MUSA + REAPER MCP case study](../experiments/2026-11-21-reaper-case-study.md) (3-track 120 BPM C-major groove using live multimodal CLAP + BM25 hybrid retrieval over all 400 audited FSLD proxy WAVs with verified pinned checkpoint `music_audioset_epoch_15_esc_90.14.pt`, plus listen-and-revise swap of `bass` from `fsld:45984` to `fsld:67193` preserving `-3.0 dB` track mix).
- Clean-machine reproduction guide: [REAPER MCP reproduction guide v1](../design/reaper-mcp-reproduction-v1.md).
- GitHub issue: [Issue #130](https://github.com/valeesGB/MUSA/issues/130) · [PR #138](https://github.com/valeesGB/MUSA/pull/138) (open for review against `main`, unmerged; issue #130 stays open until merge).

## Blockers and next action

- Blockers: None.
- Next action: RM-008 milestones M1–M4 are complete; review and merge open RM-008 pull requests when ready.

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Case study record: [2026-11-21 Qualitative MUSA + REAPER MCP case study](../experiments/2026-11-21-reaper-case-study.md)
- Reproduction guide: [REAPER MCP reproduction guide v1](../design/reaper-mcp-reproduction-v1.md)
- Registry: [Task registry](index.md)

## Change history

- 2026-11-20: Created draft task ([Issue #130](https://github.com/valeesGB/MUSA/issues/130)).
- 2026-11-21: Executed live macOS REAPER 7.84 case study (v1 + bass swap revision), saved sanitized JSON/`.rpp` artifacts, and published reproduction guide.
- 2026-11-22: Extracted the full 400-loop FSLD proxy CLAP dense bundle on `valerio-ws` (RTX 4070), added `--checkpoint`/`--device` multimodal text retrieval to `scripts/run_reaper_case_study.py`, and re-ran the live macOS REAPER 7.84 case study with verified pinned CLAP (`encoder_loaded=true`, `encoder_verified=true`; `fsld:45984 -> fsld:67193` bass swap), refreshing all five artifacts and docs.
