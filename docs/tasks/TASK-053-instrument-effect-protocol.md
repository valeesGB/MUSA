# TASK-053 · Freeze the instrument and effect protocol

| Field | Value |
| --- | --- |
| ID | TASK-053 |
| Parent roadmap | [RM-006](../roadmaps/RM-006-instrument-effect-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-19 |
| Dependencies | none |

## Objective

Freeze the inputs and acceptance rules prospectively.

## Prerequisites and constraints

Use the draft protocol and recheck the inherited RM-005 runtime and model manifests.

## Implementation steps

1. Finalize three English phrases for each of the 20 labels and four instrument-only controls.
2. Materialize exact prompts, labels, seeds, splits and generator/retriever pins.
3. Freeze resource limits, stop rules, ranking and metric definitions, and verify the checksum receipt.

## Deliverables

Versioned protocol, inputs and checksum receipt.

## Acceptance criteria

- [x] The manifest has 800 unique attempts (160 development, 640 held out) and 64 queries with complete label coverage.
- [x] Pins, settings, resource limits and metric rules are explicit and the receipt verifies before generation.

## Verification evidence

The [frozen inputs](../../benchmarks/instrument-effect-v1/) passed all 11 checksum
checks. The structural verifier confirmed 160 development and 640 held-out
attempts, 60 crossed queries and four controls. Receipt SHA-256:
`db6f02d2f054913576ad0478f352481cfcfbeacfd8073340ef30efae296ad2a6`.

[Issue #118](https://github.com/valeesGB/MUSA/issues/118) · [PR #121](https://github.com/valeesGB/MUSA/pull/121) merged into the RM-006 development branch.

## Blockers and next action

Inputs are ready for [TASK-054](TASK-054-instrument-effect-corpus.md).

## Related files and memory

[Frozen protocol](../evaluation/instrument-effect-protocol-v1.md) and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the task.
