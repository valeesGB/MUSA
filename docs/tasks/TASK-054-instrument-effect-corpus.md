# TASK-054 · Generate and audit the instrument and effect corpus

| Field | Value |
| --- | --- |
| ID | TASK-054 |
| Parent roadmap | [RM-006](../roadmaps/RM-006-instrument-effect-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-19 |
| Dependencies | [TASK-053](TASK-053-instrument-effect-protocol.md) |

## Objective

Build the corpus and publish the reconciled attempt ledger.

## Prerequisites and constraints

Use only frozen requests and reuse the RM-005 runner and ledger conventions. Keep WAVs local.

## Implementation steps

1. Extend requests and queries with effect IDs and key ledger entries by instrument, effect and seed.
2. Run development first, then held-out generation under the frozen limits. Record every terminal state.
3. Verify WAV and decoded PCM hashes, inventory collisions and report condition and split yield.

## Deliverables

Portable ledger and corpus audit, with usable audio retained locally.

## Acceptance criteria

- [x] All 800 attempts reconcile and every usable clip has verified hashes.
- [x] Cross-split duplicates, identical audio with conflicting labels, and labels with zero held-out positives are explicitly checked and block aggregate scoring.

## Verification evidence

[Corpus audit](../experiments/2026-11-19-rm006-instrument-effect-corpus.md) records 800 terminal attempts and
800 verified WAV and PCM receipts. Every held-out label has 32 positives, with
zero collisions and no scoring gate findings. [Issue #119](https://github.com/valeesGB/MUSA/issues/119) · [PR #122](https://github.com/valeesGB/MUSA/pull/122) merged into the RM-006 development branch.

## Blockers and next action

The verified catalog is ready for [TASK-055](TASK-055-instrument-effect-retrieval.md).

## Related files and memory

[Frozen protocol](../evaluation/instrument-effect-protocol-v1.md) and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the task.
