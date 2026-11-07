# TASK-029: Define dataset and analysis contracts

| Field | Value |
| --- | --- |
| ID | TASK-029 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-028](TASK-028-synthetic-protocol.md) |
| Enables | [TASK-030](TASK-030-audio-generation.md), [TASK-031](TASK-031-audio-screening.md) |
| Milestone | M2 |
| GitHub issue | [59](https://github.com/valeesGB/MUSA/issues/59) |

GitHub dependencies: [TASK-028](https://github.com/valeesGB/MUSA/issues/58). Enables: [TASK-030](https://github.com/valeesGB/MUSA/issues/60), [TASK-031](https://github.com/valeesGB/MUSA/issues/61).

## Objective

Define dataset and analysis contracts for RM-003 M2. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Define specification, attempt, clip, reference, classifier, measurement, screening and annotation schemas.
2. Specify versioned provenance, state transitions, cache identities and error semantics.
3. Validate representative success, unknown, rejection, failure and invalid-provenance fixtures.

## Deliverables

- Versioned specifications and fixtures for candidate manifests, classifier outputs, acoustic measurements, screening records and future human annotations.

## Acceptance criteria

- [ ] Keep requested labels, measurements, classifier-supported labels and future human annotations in separate fields with explicit provenance.
- [ ] Validate fixtures for complete scores, versioned mappings, source/checkpoint/configuration identities, hashes, split ownership and unknown/error states.
- [ ] Represent every generation attempt and screening disposition without dropping failures or conflating scores with calibrated probabilities.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Define specification, attempt, clip, reference, classifier, measurement, screening and annotation schemas.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
