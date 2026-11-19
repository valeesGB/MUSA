# TASK-053 · Freeze the instrument and effect protocol

| Field | Value |
| --- | --- |
| ID | TASK-053 |
| Parent roadmap | [RM-006](../roadmaps/RM-006-instrument-effect-retrieval.md) |
| Status | todo |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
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

- [ ] The manifest has 800 unique attempts (160 development, 640 held out) and 64 queries with complete label coverage.
- [ ] Pins, settings, resource limits and metric rules are explicit and the receipt verifies before generation.

## Verification evidence

Pending execution.

## Blockers and next action

Confirm resource limits and finalize query wording.

## Related files and memory

[Draft protocol](../evaluation/instrument-effect-protocol-draft.md) and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the task.
