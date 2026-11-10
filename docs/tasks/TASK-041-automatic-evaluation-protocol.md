# TASK-041: Freeze automatic evaluation protocol

| Field | Value |
| --- | --- |
| ID | TASK-041 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | todo |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | TASK-040 |
| GitHub issue | [#89](https://github.com/valeesGB/MUSA/issues/89) |
| Milestone | M1 |

## Objective

Freeze reference eligibility, controls, splits, metrics and inference settings before evaluating new outcomes.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This is planned work;
no acquisition, rendering, new model inference or experiment is performed by
registration. No human listening, annotation collection or listening-based review.
Preserve original release bytes, prompt labels, abstentions and null receipts.
Reference suitability, numerical tolerances and runtime remain TODO until TASK-041.

## Implementation steps

1. Use TASK-040 findings to select references and record exact source versions, hashes, seeds and generation/rendering recipes.
2. Separate development from held-out evaluation by underlying composition, source and rendering family, preventing transformed duplicates from crossing splits.
3. Freeze field metrics, tempo ambiguity rules, transformations, distractors, description paraphrases, ties, unavailable states and any tolerances. State confidence-interval and resampling units.
4. Define output schemas and acceptance as reproducible evidence with supported/limited/inconclusive/unsupported dispositions, rather than a required favorable score.
5. Record that existing 192-clip results have already been seen; no retrospective held-out claim. Set explicit resource bounds before acquisition or new inference.

## Deliverables

- Versioned task outputs with provenance and reproducible commands.
- Registered design/evaluation and experiment notes as appropriate; large audio outside Git.

## Acceptance criteria

- [ ] A versioned checksummed protocol is frozen before new evaluation execution.
- [ ] All scoped fields have reference/metric definitions or explicit unsupported dispositions.
- [ ] No prompt value or assessor agreement is used as independent reference truth.

## Verification evidence

Not started. Planning published in [PR #94](https://github.com/valeesGB/MUSA/pull/94), open/unmerged against `dev/rm-004-automatic-evaluation`.
No new measurements, reference availability or accuracy claimed.

## Blockers and next action

- Prerequisites: TASK-040; reference/resource choices remain unconfirmed until audit/freeze.
- Next action: follow the implementation steps after dependencies are accepted.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.
