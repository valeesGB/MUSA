# TASK-042: Evaluate duration and tempo against controlled references

| Field | Value |
| --- | --- |
| ID | TASK-042 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | todo |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | TASK-041 |
| GitHub issue | [#90](https://github.com/valeesGB/MUSA/issues/90) |
| Milestone | M2 |

## Objective

Measure duration and tempo estimator behavior with known timing and documented domain limits.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This is planned work;
no acquisition, rendering, new model inference or experiment is performed by
registration. No human listening, annotation collection or listening-based review.
Preserve original release bytes, prompt labels, abstentions and null receipts.
Reference suitability, numerical tolerances and runtime remain TODO until TASK-041.

## Implementation steps

1. Build reproducible frame/rate controls and timed rhythmic controls spanning requested tempos plus frozen off-grid tempi, meters, onset densities and timbres.
2. Include silence, weak/absent pulse, sustained sounds, syncopation, mixtures and half/double ambiguities; distinguish event timing from perceived musical beat.
3. Run the existing pinned estimator. Report direct BPM error, protocol-defined accuracy, octave-related errors, coverage and failure behavior. Test the 120-BPM prior sensitivity only as a separately versioned diagnostic.
4. Apply only protocol-frozen transformations and report robustness separately from reference accuracy. Reuse saved generated estimates for descriptive stratification across all 192 originals.
5. Record exact commands, inputs, package pins, hashes and uncertainty; do not attribute generated mismatches to the generator without a reference.

## Deliverables

- Versioned task outputs with provenance and reproducible commands.
- Registered design/evaluation and experiment notes as appropriate; large audio outside Git.

## Acceptance criteria

- [ ] Known frame/rate and timed-control references reproduce and join to exact audio hashes.
- [ ] Direct/metrical tempo results, unavailable cases and uncertainty are reported per eligible stratum.
- [ ] Generated-domain accuracy remains unresolved wherever independently known timing is absent.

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
