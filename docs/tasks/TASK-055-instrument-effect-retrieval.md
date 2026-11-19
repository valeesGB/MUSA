# TASK-055 · Run instrument and effect retrieval and publish evidence

| Field | Value |
| --- | --- |
| ID | TASK-055 |
| Parent roadmap | [RM-006](../roadmaps/RM-006-instrument-effect-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-19 |
| Dependencies | [TASK-054](TASK-054-instrument-effect-corpus.md) |

## Objective

Compare all three retrievers and two reference rankings and publish replayable evidence.

## Prerequisites and constraints

Use the frozen protocol and an audited catalog. Check every model on development audio before ranking held-out audio.

## Implementation steps

1. Run CLAP, MuQ-MuLan Large and CLaMP 3 SAAS on the common held-out catalog, with seeded random and exact prompt-label references.
2. Compute within-instrument AP, full-catalog AP and precision@5, group summaries, phrasing spread and paired model differences.
3. Report instrument-only controls and directed same-seed effect comparisons with complete-pair denominators.
4. Verify hand-ranked fixtures and reproduce the report from saved rankings without inference.

## Deliverables

Checksummed rankings, replayable metrics and a dated experiment report examining retrieval failures.

## Acceptance criteria

- [x] All five methods cover the same eligible held-out catalog and frozen query set.
- [x] Fixtures verify metric and gate behavior, and replay reproduces results and denominators without inference.
- [x] The report covers condition yield, per-effect confusions, controls and the limits of prompt-derived labels.

## Verification evidence

The [retrieval experiment](../experiments/2026-11-19-rm006-instrument-effect-retrieval.md) records
development smoke checks, 64 rankings of 640 clips for each of the five
methods, and inferences from pinned model assets. Checksums and artifact-only
replay verified the metrics and denominators. The report includes full-ranking
AP and reproducible Hit@k, precision@k, and recall@k plots for joint queries
and instrument-only controls. All 340 tests passed.
[Issue #120](https://github.com/valeesGB/MUSA/issues/120) · [PR #123](https://github.com/valeesGB/MUSA/pull/123) merged into the RM-006 development branch.

## Blockers and next action

The protocol, corpus, and retrieval evidence are integrated on the development branch.

## Related files and memory

[Frozen protocol](../evaluation/instrument-effect-protocol-v1.md) and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the task.
