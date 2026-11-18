# TASK-050: Evaluate single-instrument retrieval and publish evidence

| Field | Value |
| --- | --- |
| ID | TASK-050 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | todo |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | TASK-048, TASK-049 |

## Objective

Measure audio-only retrieval with prompt-derived and assessor-supported relevance.

## Prerequisites and constraints

Follow the owning roadmap. Preserve original release evidence and use the
single-target, automatic-only scope. Execution starts after protocol approval.

## Implementation steps

1. Build the held-out audio index and run frozen text queries and baselines.
2. Compute prompt-target metrics and assessor-supported top-five bounds where eligible. Verify artifact joins and deterministic report replay.

## Deliverables

- Rankings, stratified report and reproducibility record.

## Acceptance criteria

- [ ] All planned queries reconcile, unresolved judgments remain visible, and the metrics replay from saved evidence.

## Verification evidence

Pending execution.

## Blockers and next action

Begin after TASK-048, TASK-049 acceptance.

## Related files and memory

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and the [task registry](index.md).

## Change history

- 2026-11-18: Registered as part of the draft pilot.
