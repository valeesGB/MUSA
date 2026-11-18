# TASK-045: Release automatic validation evidence and limitations

| Field | Value |
| --- | --- |
| ID | TASK-045 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | done |
| Created | 2026-11-10 |
| Updated | 2026-11-18 |
| Dependencies | TASK-042, TASK-043, TASK-044 |
| GitHub issue | [#93](https://github.com/valeesGB/MUSA/issues/93) |
| Milestone | M4 |

## Objective

Publish reproducible automatic evaluation evidence with calibrated claims and preserved original dataset.

## Prerequisites and constraints

Follow the checksummed TASK-041 protocol and shared-control amendment.
Preserve original release bytes, prompt labels, abstentions and null receipts.
The run is automatic-only and offline.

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

- [x] Every scoped method has evidence or an explicit unsupported/inconclusive disposition with reason.
- [x] Report replays from saved evidence and all 192 released originals/labels/histories are unchanged.
- [x] Claims expose domain, reference provenance, uncertainty and limits; no human listening is required.

## Verification evidence

Checksummed portable archive with 5,382 observations, 3,944 paired comparisons and inference-free replay of grouped summaries.
See the [run record](../experiments/2026-11-18-automatic-evaluation.md) and its checksummed archive.
[PR #100](https://github.com/valeesGB/MUSA/pull/100) is open for review against `dev/rm-004-automatic-evaluation`.

## Blockers and next action

Implementation and evidence are complete. The task PR awaits review and integration.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.

- 2026-11-18: Recorded verified evidence and opened the implementation PR.
