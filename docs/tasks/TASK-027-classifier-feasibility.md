# TASK-027: Survey and validate classifier candidates

| Field | Value |
| --- | --- |
| ID | TASK-027 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | cancelled |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | none |
| Enables | none |
| Milestone | outside active roadmap |
| GitHub issue | [57](https://github.com/valeesGB/MUSA/issues/57) |

GitHub dependencies: none. Enables: [TASK-028](https://github.com/valeesGB/MUSA/issues/58), [TASK-031](https://github.com/valeesGB/MUSA/issues/61).

## Current disposition

Retired from the active roadmap; default M1 is TASK-036. Experimental work remains
separately in [PR #68](https://github.com/valeesGB/MUSA/pull/68), unmerged and not
imported into main. The original planning text below is historical. Cancellation
here describes the removed roadmap work, not the state or outcome of PR #68.

## Objective

Survey and validate classifier candidates for RM-003 M1. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Verify official sources and reference provenance; register source notes in the literature index.
2. Run bounded reference validation only during later authorized execution; preserve all predictions and failures.
3. Publish class eligibility and limitations before protocol selection.

## Deliverables

- Source-verified Essentia instrument-tagging and PANNs survey with vocabularies, mappings, licenses, runtime and short-clip limitations.
- Independent labeled development and held-out reference manifests, per-class precision/recall and coverage, with eligible classes or an explicit no-go.

## Acceptance criteria

- [ ] Assess supported classes and mappings against independently labeled reference audio; generation prompts are not reference labels.
- [ ] Record per-class precision/recall, coverage, runtime, licensing and short-clip limitations on separate development and held-out references.
- [ ] Preserve negative findings and identify eligible classes or record no-go without silently replacing unsupported targets.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: none for planning; execution has not started.
- Next action: Verify official sources and reference provenance; register source notes in the literature index.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
