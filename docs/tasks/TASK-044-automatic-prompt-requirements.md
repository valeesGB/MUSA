# TASK-044: Assess additional prompt requirements automatically

| Field | Value |
| --- | --- |
| ID | TASK-044 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | todo |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | TASK-041 |
| GitHub issue | [#92](https://github.com/valeesGB/MUSA/issues/92) |
| Milestone | M3 |

## Objective

Add bounded automatic evidence about isolation, vocals, artifacts and potential loop usability.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This is planned work;
no acquisition, rendering, new model inference or experiment is performed by
registration. No human listening, annotation collection or listening-based review.
Preserve original release bytes, prompt labels, abstentions and null receipts.
Reference suitability, numerical tolerances and runtime remain TODO until TASK-041.

## Implementation steps

1. Audit candidate deterministic diagnostics for silence, clipping, channel cancellation, onset/offset discontinuities and boundary timing; freeze controls and semantics before use.
2. Assess feasibility of no-vocal and single-part checks using protocol-approved controls or pinned automatic tools. Multiple sources cannot be established merely by low similarity to an instrument description.
3. Evaluate supported diagnostics on known positive/negative controls; preserve confounds such as distorted timbres, transients, reverberation and quiet signals.
4. Run supported checks over all 192 released originals into a new sidecar. Unsupported vocals/isolation or musical-quality judgments remain explicitly unresolved.
5. Report loop boundary and beat-alignment evidence only as loop diagnostics; ten-second duration and endpoint continuity do not establish musically seamless looping.

## Deliverables

- Versioned task outputs with provenance and reproducible commands.
- Registered design/evaluation and experiment notes as appropriate; large audio outside Git.

## Acceptance criteria

- [ ] Every additional prompt requirement has a tested automatic diagnostic or concrete unsupported disposition.
- [ ] All 192 attempts retain coverage, failures and exact audio identity in an additive sidecar.
- [ ] No global musical-quality pass or independently validated isolation/vocal claim is inferred from proxy scores.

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
