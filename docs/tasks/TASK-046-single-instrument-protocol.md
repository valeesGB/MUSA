# TASK-046: Freeze the single-instrument pilot protocol

| Field | Value |
| --- | --- |
| ID | TASK-046 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | none |
| Pull request | [#108](https://github.com/valeesGB/MUSA/pull/108) (open against main) |

## Objective

Specify the pilot before creating outcomes.

## Prerequisites and constraints

Follow the owning roadmap. Preserve original release evidence and use the
single-target, automatic-only scope. Execution starts after protocol approval.

## Implementation steps

1. Freeze the exact templates, instrument IDs, seed splits, retrieval query bank and fixed generator settings.
2. Audit independent reference eligibility and freeze an assessor feasibility gate, scoring rules and compute caps.

## Deliverables

- Checksummed protocol, input lists and resource preflight.

## Acceptance criteria

- [x] All experiment choices have frozen values or explicit unsupported dispositions before execution.

## Verification evidence

The [candidate protocol](../evaluation/single-instrument-protocol-v1.md) defines the 96 requests, 12 queries, resource caps and reference disposition. The checked-in SHA-256 receipt binds the exact inputs and model/runtime pins.

## Blockers and next action

Protocol approved by the user. Continue with TASK-047. Reference eligibility is unsupported for all four targets under v1.

## Related files and memory

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and the [task registry](index.md).

## Change history

- 2026-11-18: Registered as part of the draft pilot.

- 2026-11-18: The user approved the frozen pilot and unsupported assessor disposition. Verified checksums, balanced inputs and offline generator preflight in PR #108.
