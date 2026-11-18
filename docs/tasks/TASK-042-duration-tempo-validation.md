# TASK-042: Evaluate duration and tempo against controlled references

| Field | Value |
| --- | --- |
| ID | TASK-042 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | done |
| Created | 2026-11-10 |
| Updated | 2026-11-18 |
| Dependencies | TASK-041 |
| GitHub issue | [#90](https://github.com/valeesGB/MUSA/issues/90) |
| Milestone | M2 |

## Objective

Measure duration and tempo estimator behavior with known timing and documented domain limits.

## Prerequisites and constraints

Follow the checksummed TASK-041 protocol and shared-control amendment.
Preserve original release bytes, prompt labels, abstentions and null receipts.
The run is automatic-only and offline.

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

- [x] Known frame/rate and timed-control references reproduce and join to exact audio hashes.
- [x] Direct/metrical tempo results, unavailable cases and uncertainty are reported per eligible stratum.
- [x] Generated-domain accuracy remains unresolved wherever independently known timing is absent.

## Verification evidence

236/236 exact format and duration matches, 48/48 held-out direct tempo hits, 1.83 BPM held-out mean absolute error and nine unavailable tempo comparisons.
See the [run record](../experiments/2026-11-18-automatic-evaluation.md) and its checksummed archive.
[PR #97](https://github.com/valeesGB/MUSA/pull/97) is open for review against `dev/rm-004-automatic-evaluation`.

## Blockers and next action

Implementation and evidence are complete. The task PR awaits review and integration.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.

- 2026-11-18: Recorded verified evidence and opened the implementation PR.
