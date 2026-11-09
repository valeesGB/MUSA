# TASK-037: Automatically assess generated samples

| Field | Value |
| --- | --- |
| ID | TASK-037 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-09 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md), [TASK-036](TASK-036-benchmark-classifier-redesign.md) |
| Enables | [TASK-038](TASK-038-prompt-coherence.md), then [TASK-034](TASK-034-synthetic-report.md) |
| GitHub issue | [70](https://github.com/valeesGB/MUSA/issues/70) |
| Milestone | M5 |

## Objective

Assess pipeline integrity and coverage automatically using existing measurements,
experimental scores and unresolved labels. Musical accuracy remains unassessed.

## Current reuse

Completed reusable integrity foundation for TASK-038. No further independent
accuracy/calibration, annotation/review or classifier-label-promotion work is
required. TASK-035 is optional and no longer a dependency. Existing checks and
historical evidence remain intact; TASK-038 should extend the report flow.

## Adopted scope

The user-selected [amendment v1](../evaluation/generated-automatic-assessment-v1.md)
replaces the original independent acquisition/accuracy requirement. Preserve the
frozen protocol/receipt, all attempts and listening materials. No new models,
training, collection or classifier-policy changes; independent receipts stay null.

## Acceptance criteria

- [x] Reconcile all 48 attempts with audio hashes, decoded PCM, evidence joins,
  measurement domains, failures, duplicate groups and label histories validated.
- [x] Export versioned JSON and Markdown outside the bundle with input/policy hashes.
- [x] Report yield, durations, descriptor coverage/failures, complete CLAP scores,
  abstention and latest per-field states without promoting unresolved labels.
- [x] Mark reference metrics not_assessed/no_independent_reference; requested BPM
  is intent only. No minimum score or forced role assignment.
- [x] Verify deterministic replay and unchanged source files, and run relevant tests.

## Verification evidence

[Recorded run](../experiments/2026-11-09-generated-assessment.md) and
[checksummed report](../experiments/artifacts/generated-assessment-v1/assessment.md).
Software/technical acceptance only; no musical correctness or independent validity.

## Blockers and next action

No blocker under amended scope. [PR #81](https://github.com/valeesGB/MUSA/pull/81) open/unmerged against `roadmap/rm-003-generated-audio`; #70 stays open until merge.
Next: TASK-038 prompt-label export and audio coherence checks, then TASK-034 release.
Technical acceptance remains complete; it does not fulfill the repurposed M5 coherence gate.

## Change history

- 2026-11-09: Original independent generated-audio validation task registered.
- 2026-11-09: User plan replaces acquisition with automatic assessment; original
  protocol preserved and versioned amendment adopted. Acceptance evidence above.

- 2026-11-09: User-approved cleanup removes independent-label research and optional
  diagnostics from the active path; TASK-038/#82 owns implementation and timbre-gap resolution.
