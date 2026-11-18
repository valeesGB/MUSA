# TASK-041: Freeze automatic evaluation protocol

| Field | Value |
| --- | --- |
| ID | TASK-041 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | done |
| Created | 2026-11-10 |
| Updated | 2026-11-18 |
| Dependencies | TASK-040 |
| GitHub issue | [#89](https://github.com/valeesGB/MUSA/issues/89) |
| Milestone | M1 |

## Objective

Freeze reference eligibility, controls, splits, metrics and inference settings before evaluating new outcomes.

## Prerequisites and constraints

Use the owning roadmap, the completed reference audit and linked RM-003
evidence. The freeze precedes acquisition, rendering and new inference.
Preserve original release bytes, prompt labels, abstentions and null receipts.
The protocol excludes human listening, annotation collection and listening-based review.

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

- [x] A versioned checksummed protocol is frozen before new evaluation execution.
- [x] All scoped fields have reference/metric definitions or explicit unsupported dispositions.
- [x] No prompt value or assessor agreement is used as independent reference truth.

## Verification evidence

The [frozen protocol](../evaluation/automatic-evaluation-protocol-v1.md) and
[SHA-256 manifest](../../benchmarks/generated-v1/automatic-evaluation-v1.sha256)
define the references, settings and reporting contract. All manifest entries and
the offline reference inventory check passed. The targeted inventory suite passed
14 tests. No new audio, inference or accuracy result was produced.
[PR #96](https://github.com/valeesGB/MUSA/pull/96) is open for review against `dev/rm-004-automatic-evaluation`.
Issue #89 remains open.

## Blockers and next action

TASK-040 is merged via [PR #95](https://github.com/valeesGB/MUSA/pull/95).
After integration of this freeze, TASK-042, TASK-043 and TASK-044 can implement
and execute their respective stages under the frozen limits.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.
- 2026-11-18: Froze the protocol and verified its inputs offline.
