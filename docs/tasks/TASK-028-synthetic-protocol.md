# TASK-028: Freeze synthetic benchmark protocol

| Field | Value |
| --- | --- |
| ID | TASK-028 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-027](TASK-027-classifier-feasibility.md) |
| Enables | [TASK-029](TASK-029-synthetic-contracts.md), [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M2 |
| GitHub issue | [58](https://github.com/valeesGB/MUSA/issues/58) |

GitHub dependencies: [TASK-027](https://github.com/valeesGB/MUSA/issues/57). Enables: [TASK-029](https://github.com/valeesGB/MUSA/issues/59), [TASK-032](https://github.com/valeesGB/MUSA/issues/62).

## Objective

Freeze synthetic benchmark protocol for RM-003 M2. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Resolve class feasibility and all proposed defaults, including a no-go path.
2. Freeze the attempt budget, split ownership, thresholds, acoustic tolerances and retrieval queries before evaluation.
3. Specify system inputs, denominators, attrition and uncertainty reporting; hash the versioned protocol.

## Deliverables

- Versioned protocol freezing the generation matrix, independent reference splits, class-specific screening thresholds, acoustic tolerances, queries, metrics and failure accounting.

## Acceptance criteria

- [ ] Derive thresholds on independent development references and check them on held-out references; classifier agreement alone is not correctness.
- [ ] Freeze settings and query paraphrases before retrieval outcomes; group specification families and derived clips across splits.
- [ ] Define fixed top-five denominators, conditional silver-label precision@5, known-label coverage, acoustic compliance, unknown/error handling and half/double-time tempo ambiguity.
- [ ] Specify audio-only retrieval inputs, exclude prompts and screening labels, and disclose metadata separately for any metadata-assisted comparison.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Resolve class feasibility and all proposed defaults, including a no-go path.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
