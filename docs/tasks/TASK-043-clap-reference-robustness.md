# TASK-043: Evaluate CLAP role and timbre robustness

| Field | Value |
| --- | --- |
| ID | TASK-043 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | todo |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | TASK-041 |
| GitHub issue | [#91](https://github.com/valeesGB/MUSA/issues/91) |
| Milestone | M2 |

## Objective

Assess current CLAP comparisons against eligible non-listening references and frozen robustness challenges.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This is planned work;
no acquisition, rendering, new model inference or experiment is performed by
registration. No human listening, annotation collection or listening-based review.
Preserve original release bytes, prompt labels, abstentions and null receipts.
Reference suitability, numerical tolerances and runtime remain TODO until TASK-041.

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

- [ ] Eligible references and their limits are explicit for every evaluated role/timbre field.
- [ ] Held-out scoring and robustness reports retain all alternatives, failures, ambiguity and abstentions.
- [ ] No description/threshold tuning uses held-out outcomes; no classifier promotion or release mutation occurs.

## Verification evidence

Not started. Planning published in [PR #94](https://github.com/valeesGB/MUSA/pull/94), open/unmerged against `dev/rm-004-automatic-evaluation`.
No new measurements, reference availability or accuracy claimed.

## Blockers and next action

- Prerequisites: TASK-041; reference/resource choices remain unconfirmed until audit/freeze.
- Next action: follow the implementation steps after dependencies are accepted.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.
