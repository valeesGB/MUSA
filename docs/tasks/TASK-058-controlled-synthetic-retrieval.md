# TASK-058 · Rank, report, and replay controlled synthetic retrieval

| Field | Value |
| --- | --- |
| ID | TASK-058 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | done |
| Created | 2026-11-21 |
| Updated | 2026-11-21 |
| Dependencies | TASK-057 |

## Objective

Smoke-test CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS on RM-007 development audio,
publish full rankings and raw scores on the 250-clip held-out catalog alongside
seeded random and exact-label references, and verify artifact-only replay of
all metrics, denominators, and plots without rerunning inference (RM-007
Milestone 3).

## Prerequisites and constraints

- Audited 375-clip corpus and cleared eligibility gates from
  [TASK-057](TASK-057-controlled-synthetic-corpus.md).
- Reuse pinned RM-005/RM-006 retrieval adapters (`CLAP`, `MuQ-MuLan Large`,
  `CLaMP 3 SAAS`) with candidate-ID tie breaking and explicit realism scope
  disclaimer.

## Implementation steps

1. Smoke-test all three models on RM-007 development clips and queries.
2. Rank all 250 held-out clips for all 125 canonical queries across the three
   models and two reference methods (`random`, `metadata`).
3. Compute Hit@1/5/10, Recall@1/5/10, Precision@k, correct counts, complete-ranking
   AP, k-sweep plots (cutoffs 1, 5, 10 marked), matched-profile effect-only AP
   (10 candidates), per-effect summaries, same-seed win/tie/loss counts, and
   paired model differences; verify artifact-only replay without inference.

## Deliverables

- Ranking, metric replay, and plotting scripts plus hand-ranked unit fixtures.
- Published checksummed rankings, figures, and dated experiment report.

## Acceptance criteria

- [x] Development smoke tests pass for CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS.
- [x] Full rankings and scores for all 125 queries over all 250 held-out clips are published with candidate-ID tie breaking.
- [x] Saved rankings reproduce every reported metric, denominator, and plot without rerunning model inference, with explicit recipe-defined relevance limits.

## Verification evidence

- Completed and verified on `2026-11-21`:
  - Executed CLAP (`34.00 s`), MuQ-MuLan Large (`47.79 s`), and CLaMP 3 SAAS (`33.97 s`) offline on one NVIDIA GeForce RTX 4070 (`valerio-ws` WSL2, CUDA `12.4`, Python `3.12.3`), each passing 125-clip development smoke checks before ranking all 250 held-out clips.
  - Published [retrieval artifacts](../experiments/artifacts/controlled-synthetic-v1-retrieval/) (`clap.json.gz`, `mulan.json.gz`, `clamp3.json.gz`, `random.json.gz`, `metadata.json.gz`, `metrics.json`, `SHA256SUMS`, `top-k.png`) and [experiment report](../experiments/2026-11-21-rm007-controlled-synthetic-retrieval.md).
  - Lead results: **CLAP** led overall (`Hit@1=16.00%`, `Hit@5=40.00%`, `Hit@10=56.80%`, `Recall@10=49.60%`, `Full AP=28.76%`, `Effect-only AP=62.11%`, `48.80%` 5-way same-seed win credit), ahead of **MuQ-MuLan Large** (`Hit@10=36.00%`, `Full AP=15.46%`, `Effect-only AP=41.54%`) and **CLaMP 3 SAAS** (`Hit@10=26.40%`, `Full AP=11.27%`, `Effect-only AP=43.89%`).
  - Verified offline artifact-only replay (`replayed_ok: true`, `metrics_sha256: 8ff44816f6cff6554cb65657f911caa088deba98eb9fe81b39d654cf9a8b8725`), all 6 `SHA256SUMS` entries `OK`, and `top-k.png` regeneration on macOS without models or WAVs.
  - Tracking: [Issue #116](https://github.com/valeesGB/MUSA/issues/116) · [PR #135](https://github.com/valeesGB/MUSA/pull/135) (open against `dev/rm-007-task-057-corpus`, branch `dev/rm-007-task-058-retrieval`).

## Blockers and next action

- Blockers: none.
- Next action: review and merge PRs [#132](https://github.com/valeesGB/MUSA/pull/132), [#134](https://github.com/valeesGB/MUSA/pull/134), and [#135](https://github.com/valeesGB/MUSA/pull/135) to integrate completed RM-007 into `main` and close [#116](https://github.com/valeesGB/MUSA/issues/116).

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-057](TASK-057-controlled-synthetic-corpus.md),
[Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered TASK-058.
