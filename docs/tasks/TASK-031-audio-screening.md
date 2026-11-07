# TASK-031: Implement classifier and acoustic screening

| Field | Value |
| --- | --- |
| ID | TASK-031 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-027](TASK-027-classifier-feasibility.md), [TASK-029](TASK-029-synthetic-contracts.md) |
| Enables | [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M3 |
| GitHub issue | [61](https://github.com/valeesGB/MUSA/issues/61) |

GitHub dependencies: [TASK-027](https://github.com/valeesGB/MUSA/issues/57), [TASK-029](https://github.com/valeesGB/MUSA/issues/59). Enables: [TASK-032](https://github.com/valeesGB/MUSA/issues/62).

## Objective

Implement classifier and acoustic screening for RM-003 M3. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Implement pinned classifier adapters with full-score outputs and independent reference checks.
2. Integrate MUSA acoustic descriptors and the frozen screening policy without changing retrieval defaults.
3. Test cache identity, invalidation, failures and deterministic rule replay.

## Deliverables

- Prompt-blind classifier inference, explicit mappings, reused MUSA acoustic extraction and versioned screening outputs with full scores.

## Acceptance criteria

- [ ] Infer without generation prompts or requested labels in classifier inputs; preserve all classifier scores and explicit vocabulary mappings.
- [ ] Reuse the existing MUSA acoustic extractor and apply frozen class-specific screening rules with accepted, uncertain and rejected states.
- [ ] Verify cache invalidation on audio/model/mapping/configuration changes, and explicit unknown, corrupt-audio and inference-failure handling.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Implement pinned classifier adapters with full-score outputs and independent reference checks.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
