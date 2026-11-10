# TASK-045: Release automatic validation evidence and limitations

| Field | Value |
| --- | --- |
| ID | TASK-045 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | todo |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | TASK-042, TASK-043, TASK-044 |
| GitHub issue | [#93](https://github.com/valeesGB/MUSA/issues/93) |
| Milestone | M4 |

## Objective

Publish reproducible automatic evaluation evidence with calibrated claims and preserved original dataset.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This is planned work;
no acquisition, rendering, new model inference or experiment is performed by
registration. No human listening, annotation collection or listening-based review.
Preserve original release bytes, prompt labels, abstentions and null receipts.
Reference suitability, numerical tolerances and runtime remain TODO until TASK-041.

## Implementation steps

1. Join checksummed protocol, references and per-method outputs into a versioned report; reuse existing source verification and replay tools.
2. Separate controlled-reference accuracy, external-domain results, robustness, automatic cross-check agreement and descriptive generated prompt adherence.
3. Report denominators, missing/ambiguous cases, field dispositions and protocol-frozen uncertainty. Keep the 96 matched template pairs and condition/seed grouping for generated comparisons.
4. Verify source preservation, deterministic replay and portability; store large/reference audio outside Git with access and reproduction instructions.
5. Record remaining limitations and future decisions without implying human validation, receipt updates, relabeling or a production policy change.

## Deliverables

- Versioned task outputs with provenance and reproducible commands.
- Registered design/evaluation and experiment notes as appropriate; large audio outside Git.

## Acceptance criteria

- [ ] Every scoped method has evidence or an explicit unsupported/inconclusive disposition with reason.
- [ ] Report replays from saved evidence and all 192 released originals/labels/histories are unchanged.
- [ ] Claims expose domain, reference provenance, uncertainty and limits; no human listening is required.

## Verification evidence

Not started. Planning published in [PR #94](https://github.com/valeesGB/MUSA/pull/94), open/unmerged against `dev/rm-004-automatic-evaluation`.
No new measurements, reference availability or accuracy claimed.

## Blockers and next action

- Prerequisites: TASK-042, TASK-043, TASK-044; reference/resource choices remain unconfirmed until audit/freeze.
- Next action: follow the implementation steps after dependencies are accepted.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.
