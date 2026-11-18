# TASK-049: Validate an independent automatic instrument assessor

| Field | Value |
| --- | --- |
| ID | TASK-049 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | TASK-046, TASK-048 |

Pull request [PR #111](https://github.com/valeesGB/MUSA/pull/111) (open).

## Objective

Determine what an automatic assessor can support on the pilot.

## Prerequisites and constraints

Follow the owning roadmap. Preserve original release evidence and use the
single-target, automatic-only scope. Execution starts after protocol approval.

## Implementation steps

1. Calibrate thresholds on independent development controls. Evaluate frozen settings on held-out single-instrument, mixture and out-of-set controls.
2. Export scores, abstentions and domain limits. Apply the assessor to generated samples only under the frozen feasibility disposition.

## Deliverables

- Reference results and joined assessment sidecar.

## Acceptance criteria

- [x] Per-class gate decisions and coverage are reported with unresolved fields and no prompt-label promotion.

## Verification evidence

The frozen reference eligibility gate was unsupported for all four targets. The local assessment sidecar joins all 96 usable clips by candidate ID and WAV hash; judged coverage was 0/96. No calibration or assessor scores are available.

## Blockers and next action

Continue with TASK-050 using prompt-target metrics and unsupported assessor bounds.

## Related files and memory

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and the [task registry](index.md).

## Change history

- 2026-11-18: Registered as part of the draft pilot.

- 2026-11-18: Exported a verified, hash-joined disposition for all 96 clips. Each class failed the approved reference eligibility gate because no eligible control manifest exists. Assessor scores and thresholds are unavailable, with zero judged clips.
