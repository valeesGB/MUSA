# TASK-032: Generate and audit the fixed pilot

| Field | Value |
| --- | --- |
| ID | TASK-032 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-028](TASK-028-synthetic-protocol.md), [TASK-030](TASK-030-audio-generation.md), [TASK-031](TASK-031-audio-screening.md) |
| Enables | [TASK-033](TASK-033-synthetic-retrieval.md), [TASK-035](TASK-035-listening-preparation.md) |
| Milestone | M4 |
| GitHub issue | [62](https://github.com/valeesGB/MUSA/issues/62) |

GitHub dependencies: [TASK-028](https://github.com/valeesGB/MUSA/issues/58), [TASK-030](https://github.com/valeesGB/MUSA/issues/60), [TASK-031](https://github.com/valeesGB/MUSA/issues/61). Enables: [TASK-033](https://github.com/valeesGB/MUSA/issues/63), [TASK-035](https://github.com/valeesGB/MUSA/issues/65).

## Objective

Generate and audit the fixed pilot for RM-003 M4. This record is planning only.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
Dependency acceptance evidence is required before execution. Technical defaults
remain proposed until TASK-028 freezes them. No downloads, generation, inference,
retrieval experiments or participant collection are part of this planning delivery.

## Implementation steps

1. Preflight frozen protocol, runner and screening identities.
2. Execute the fixed budget and screen all candidates with explicit terminal outcomes.
3. Audit all dispositions and publish immutable manifests and aggregate counts; keep large audio outside Git.

## Deliverables

- Fixed-budget candidate ledger, accepted/uncertain/rejected exports and audit of integrity, splits, balance, failures and attrition.

## Acceptance criteria

- [ ] Complete and account for every attempt in the frozen budget; do not silently replace failed candidates.
- [ ] Export accepted, uncertain and rejected candidates with full provenance and failure reasons; retain unknown labels.
- [ ] Audit hashes, specification-family and derived-clip split ownership, class balance, failures and attrition against the frozen protocol.

## Verification evidence

Not started. Planning/link checks do not satisfy implementation acceptance.
Record later commands, versions, outcomes and dated evidence in the
[experiment index](../experiments/index.md).

## Blockers and next action

- Blockers: dependency acceptance pending.
- Next action: complete dependencies, then Preflight frozen protocol, runner and screening identities.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
