# TASK-044: Assess additional prompt requirements automatically

| Field | Value |
| --- | --- |
| ID | TASK-044 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | done |
| Created | 2026-11-10 |
| Updated | 2026-11-18 |
| Dependencies | TASK-041 |
| GitHub issue | [#92](https://github.com/valeesGB/MUSA/issues/92) |
| Milestone | M3 |

## Objective

Add bounded automatic evidence about isolation, vocals, artifacts and potential loop usability.

## Prerequisites and constraints

Follow the checksummed TASK-041 protocol and shared-control amendment.
Preserve original release bytes, prompt labels, abstentions and null receipts.
The run is automatic-only and offline.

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

- [x] Every additional prompt requirement has a tested automatic diagnostic or concrete unsupported disposition.
- [x] All 192 attempts retain coverage, failures and exact audio identity in an additive sidecar.
- [x] No global musical-quality pass or independently validated isolation/vocal claim is inferred from proxy scores.

## Verification evidence

22/22 technical control rows and 192/192 release rows, including 24 full-scale excursion flags and 66 endpoint flags on generated audio.
See the [run record](../experiments/2026-11-18-automatic-evaluation.md) and its checksummed archive.
[PR #99](https://github.com/valeesGB/MUSA/pull/99) is open for review against `dev/rm-004-automatic-evaluation`.

## Blockers and next action

Implementation and evidence are complete. The task PR awaits review and integration.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.

- 2026-11-18: Recorded verified evidence and opened the implementation PR.
