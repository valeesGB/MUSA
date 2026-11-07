# TASK-033: Compare retrieval systems

## Scope clarification — 2026-11-07

RM-002 is discontinued; its closed PR chain is not a dependency for execution.
Any planned FIGMA comparison requires a separately scoped extraction from the
[preserved implementation](https://github.com/valeesGB/MUSA/tree/archive/rm-002-research-2026-11-07)
into main, without importing judge defaults or reopening the discontinued study.
All protocol and feasibility gates remain in force; no experiment has started.


| Field | Value |
| --- | --- |
| ID | TASK-033 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md) |
| Enables | [TASK-034](TASK-034-synthetic-report.md) |
| Milestone | M5 |
| GitHub issue | [63](https://github.com/valeesGB/MUSA/issues/63) |

GitHub dependencies: [TASK-032](https://github.com/valeesGB/MUSA/issues/62). Enables: [TASK-034](https://github.com/valeesGB/MUSA/issues/64).

## Objective

Compare retrieval systems for RM-003 M5. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Audit required retrieval code and PR prerequisites before execution; freeze adapters and common candidate inputs.
2. Run the predeclared systems and save all ranks, slot statuses, inputs and provenance.
3. Independently recount metrics and report coverage, conditional semantics and numeric compliance separately.

## Deliverables

- Saved A/B/D and standalone FIGMA rankings on common synthetic inputs plus reproducible silver-label, acoustic and coverage summaries.

## Acceptance criteria

- [ ] Evaluate existing A/B/D and standalone FIGMA on common synthetic inputs with prewritten queries, grouped splits and fixed top-five slots.
- [ ] Exclude generation prompts and screening labels from primary audio-only retrieval inputs; disclose separately any metadata-assisted inputs and results.
- [ ] Reproduce conditional silver-label precision@5, known-label coverage and numeric acoustic compliance from saved artifacts, retaining unknowns, empty slots and failures.
- [ ] Preserve existing FSLD artifacts, defaults, judge evidence and final-evaluation gates; make no human-validity claim.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Audit required retrieval code and PR prerequisites before execution; freeze adapters and common candidate inputs.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
