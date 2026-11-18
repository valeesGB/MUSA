# TASK-048: Generate and audit the single-instrument pilot

| Field | Value |
| --- | --- |
| ID | TASK-048 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | todo |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | TASK-047 |

## Objective

Create the balanced synthetic candidate library from frozen requests.

## Prerequisites and constraints

Follow the owning roadmap. Preserve original release evidence and use the
single-target, automatic-only scope. Execution starts after protocol approval.

## Implementation steps

1. Run the pinned generator in split order, preserving seeds, artifacts and failure reasons.
2. Verify format and content hashes, reconcile coverage by class and split, and retain every usable clip.

## Deliverables

- Local audio bundle and checksummed attempt inventory.

## Acceptance criteria

- [ ] Every frozen attempt has one terminal state and usable audio verifies against its recorded hash.

## Verification evidence

Pending execution.

## Blockers and next action

Begin after TASK-047 acceptance.

## Related files and memory

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and the [task registry](index.md).

## Change history

- 2026-11-18: Registered as part of the draft pilot.
