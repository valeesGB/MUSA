# TASK-031: Implement generated-sample measurements and labeling pipeline

| Field | Value |
| --- | --- |
| ID | TASK-031 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-029](TASK-029-synthetic-contracts.md), [TASK-036](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/tasks/TASK-036-benchmark-classifier-redesign.md) |
| Enables | [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M3 |
| GitHub issue | [61](https://github.com/valeesGB/MUSA/issues/61) |

## Objective

Produce compatible measurements, experimental classifier outputs and versioned label records for generated audio.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). This task is
unstarted. Current edits change planning only; no experiment or collection starts
here. Compatible MUSA fields remain intact; external-benchmark validation and
retrieval comparison are outside the current deliverable. GitHub wording is not
yet synchronized with these local task records.

## Implementation steps

1. Implement TASK-029 dataset/sidecar records without forcing synthetic audio through FSLD-only production identities.
2. Reuse MUSA acoustic computation where compatible and TASK-036 prediction interfaces; keep all native scores, nullable receipts, unsupported fields and errors.
3. Implement deterministic provisional/final label-state transitions and annotation imports under TASK-028 policy; preserve raw evidence and review history.
4. Verify audio/hash joins, cache invalidation, resume/failure isolation and bounded generated-style fixtures; leave classifier accuracy to TASK-037.

## Deliverables

- Produce compatible measurements, experimental classifier outputs and versioned label records for generated audio.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [ ] Export descriptors with existing fields/units and distinct estimated versus annotated BPM; key stays unknown if unsupported.
- [ ] Preserve exactly four role score keys, native instrument diagnostics, nullable decisions/receipts and explicit failure states.
- [ ] Keep provisional predictions separate from independently supported final labels; prompts and classifier agreement never become reference truth.
- [ ] Verify label-state replay, annotation import, hash joins, cache invalidation and failures; no engine/CLI indexing or retrieval ranking gate.

## Verification evidence

Not started. Documentation checks are not execution acceptance or measured
validation evidence. Record commands/outcomes in dated experiment notes.

## Blockers and next action

- Blockers: upstream task acceptance and applicable generation/annotation resources remain pending.
- Next action: complete dependencies, then implement TASK-029 dataset/sidecar records without forcing synthetic audio through FSLD-only production identities.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[compatible fields](../design/retrieval-contracts-v1.md),
[classifier design](../design/benchmark-classifiers-v2.md),
[experiment index](../experiments/index.md).

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.

- 2026-11-08: Added TASK-036 classifier-redesign handoff as an explicit dependency;
  schema conformance and musical-function validation remain separate requirements.

- 2026-11-09: Retain compatible fields; classifier accuracy validation moves to
  generated sounds in TASK-037 after generation, with no external-benchmark gate.
- 2026-11-09: Refocused on artificial-sample generation, labeling and validation;
  current milestone/dependencies replace earlier retrieval-oriented acceptance.
