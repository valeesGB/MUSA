# TASK-047: Define instrument-focused sample and retrieval contracts

| Field | Value |
| --- | --- |
| ID | TASK-047 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | TASK-046 |

Pull request [PR #109](https://github.com/valeesGB/MUSA/pull/109) (open).

## Objective

Represent generation intent, evidence and ranked outputs with stable joins.

## Prerequisites and constraints

Follow the owning roadmap. Preserve original release evidence and use the
single-target, automatic-only scope. Execution starts after protocol approval.

## Implementation steps

1. Reuse compatible generation and artifact records. Add an instrument target without requiring role or BPM.
2. Validate stage and reference states, duplicate/split checks, hash joins, and separation of labels from retriever inputs.

## Deliverables

- Versioned schemas and round-trip validation.

## Acceptance criteria

- [x] All lifecycle states round-trip and invalid joins, duplicate identities and retrieval input leakage are rejected.

## Verification evidence

The focused contract test exercises round trips and invalid input rejection.

## Blockers and next action

Continue with TASK-048.

## Related files and memory

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and the [task registry](index.md).

## Change history

- 2026-11-18: Registered as part of the draft pilot.

- 2026-11-18: Verified round trips for all attempt states, balanced frozen inputs, duplicate and cross-split detection, hash-bound candidate identities and rejection of labels in audio input records with the focused pytest check.
