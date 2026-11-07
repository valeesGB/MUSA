# TASK-030: Implement resumable audio generation

| Field | Value |
| --- | --- |
| ID | TASK-030 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-029](TASK-029-synthetic-contracts.md) |
| Enables | [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M3 |
| GitHub issue | [60](https://github.com/valeesGB/MUSA/issues/60) |

GitHub dependencies: [TASK-029](https://github.com/valeesGB/MUSA/issues/59). Enables: [TASK-032](https://github.com/valeesGB/MUSA/issues/62).

## Objective

Implement resumable audio generation for RM-003 M3. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Check local compatibility and pin the proposed Stable Audio 3 Medium or document a replacement before batch generation.
2. Implement the fixed attempt ledger, atomic outputs and provenance-bound resume.
3. Run bounded smoke and interruption/resume checks; record commands and evidence in experiments.

## Deliverables

- Isolated locked uv generation environment, pinned generator source/checkpoint, resumable attempt runner and bounded real smoke evidence.

## Acceptance criteria

- [ ] Pin Stable Audio 3 source/checkpoint and runtime in an isolated locked uv environment; document compatibility and licensing before use.
- [ ] Verify a bounded real smoke run with complete attempt provenance, seeds, prompts, settings, hashes, timings and explicit errors.
- [ ] Verify interruption/resume without duplicate or silently replaced attempts; document any generator replacement before batch generation.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Check local compatibility and pin the proposed Stable Audio 3 Medium or document a replacement before batch generation.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
