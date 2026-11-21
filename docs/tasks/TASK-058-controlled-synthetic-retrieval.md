# TASK-058 · Rank, report, and replay controlled synthetic retrieval

| Field | Value |
| --- | --- |
| ID | TASK-058 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | todo |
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

- [ ] Development smoke tests pass for CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS.
- [ ] Full rankings and scores for all 125 queries over all 250 held-out clips are published with candidate-ID tie breaking.
- [ ] Saved rankings reproduce every reported metric, denominator, and plot without rerunning model inference, with explicit recipe-defined relevance limits.

## Verification evidence

Not started.

## Blockers and next action

- Blockers: awaits [TASK-057](TASK-057-controlled-synthetic-corpus.md).
- Next action: wait for audited corpus delivery from TASK-057.

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-057](TASK-057-controlled-synthetic-corpus.md),
[Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered TASK-058.
