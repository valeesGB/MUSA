# TASK-043: Evaluate CLAP role and timbre robustness

| Field | Value |
| --- | --- |
| ID | TASK-043 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | done |
| Created | 2026-11-10 |
| Updated | 2026-11-18 |
| Dependencies | TASK-041 |
| GitHub issue | [#91](https://github.com/valeesGB/MUSA/issues/91) |
| Milestone | M2 |

## Objective

Assess current CLAP comparisons against eligible non-listening references and frozen robustness challenges.

## Prerequisites and constraints

Follow the checksummed TASK-041 protocol and shared-control amendment.
Preserve original release bytes, prompt labels, abstentions and null receipts.
The run is automatic-only and offline.

## Implementation steps

1. Render or acquire only protocol-approved instrument/function controls; keep construction metadata distinct from perceptual truth.
2. Compare existing four-role and within-role two-timbre scores with a frozen all-eight-timbre diagnostic, plausible distractors, mixtures, unsupported cases and ambiguous roles.
3. Test frozen text paraphrases and audio transformations; keep role wording controlled where timbre varies. Report ranks, exact ties, margins, confusion and instability against eligible references.
4. Use the pinned encoder as baseline. Any additional automatic assessor requires a documented version/resource decision and is a cross-check, never ground truth by agreement.
5. Retain existing unconditional abstention and null receipts. If a control cannot establish functional role or acoustic identity, report robustness only rather than accuracy.

## Deliverables

- Versioned task outputs with provenance and reproducible commands.
- Registered design/evaluation and experiment notes as appropriate; large audio outside Git.

## Acceptance criteria

- [x] Eligible references and their limits are explicit for every evaluated role/timbre field.
- [x] Held-out scoring and robustness reports retain all alternatives, failures, ambiguity and abstentions.
- [x] No description/threshold tuning uses held-out outcomes; no classifier promotion or release mutation occurs.

## Verification evidence

2,568/2,568 available score rows, with held-out unique construction-tag top-1 counts of 20/48 for four roles and 7/48 for all eight timbres.
See the [run record](../experiments/2026-11-18-automatic-evaluation.md) and its checksummed archive.
[PR #98](https://github.com/valeesGB/MUSA/pull/98) is open for review against `dev/rm-004-automatic-evaluation`.

## Blockers and next action

Implementation and evidence are complete. The task PR awaits review and integration.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.

- 2026-11-18: Recorded verified evidence and opened the implementation PR.
