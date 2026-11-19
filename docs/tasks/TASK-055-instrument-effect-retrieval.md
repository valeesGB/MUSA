# TASK-055 · Run instrument and effect retrieval and publish evidence

| Field | Value |
| --- | --- |
| ID | TASK-055 |
| Parent roadmap | [RM-006](../roadmaps/RM-006-instrument-effect-retrieval.md) |
| Status | todo |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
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

- [ ] All five methods cover the same eligible held-out catalog and frozen query set.
- [ ] Fixtures verify metric and gate behavior, and replay reproduces results and denominators without inference.
- [ ] The report covers condition yield, per-effect confusions, controls and the limits of prompt-derived labels.

## Verification evidence

Pending execution.

## Blockers and next action

Begin after TASK-054 provides the audited ledger and gate results.

## Related files and memory

[Draft protocol](../evaluation/instrument-effect-protocol-draft.md) and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the task.
