# TASK-034: Publish evidence and reproduction guide

| Field | Value |
| --- | --- |
| ID | TASK-034 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-033](TASK-033-synthetic-retrieval.md) |
| Enables | none |
| Milestone | M5 |
| GitHub issue | [64](https://github.com/valeesGB/MUSA/issues/64) |

GitHub dependencies: [TASK-033](https://github.com/valeesGB/MUSA/issues/63). Enables: none.

## Objective

Publish evidence and reproduction guide for RM-003 M5. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Inventory code, environments, protocol versions, manifests and external audio locations.
2. Reproduce automatic summaries independently and trace report claims to evidence.
3. Assess M1–M5, document reproduction limits and link listening preparation status without claiming human-validated labels.

## Deliverables

- Traceable automatic-phase report, artifact inventory and reproduction commands with independently reproduced summaries and milestone assessment.

## Acceptance criteria

- [ ] Link every automatic-phase claim to verified sources or saved measured evidence and publish commands, versions, inputs and artifact inventory.
- [ ] Independently reproduce summary tables from saved artifacts and assess M1–M5 against acceptance evidence.
- [ ] Report classifier/reference limitations, selection bias, attrition, unknowns, coverage and uncertainty; keep M6 and human validation explicitly separate.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Inventory code, environments, protocol versions, manifests and external audio locations.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
