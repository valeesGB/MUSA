# TASK-031: Implement generated-sample measurements and labeling pipeline

| Field | Value |
| --- | --- |
| ID | TASK-031 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-029](TASK-029-synthetic-contracts.md), [TASK-036](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-036-benchmark-classifier-redesign.md) |
| Enables | [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M3 |
| GitHub issue | [61](https://github.com/valeesGB/MUSA/issues/61) |

## Objective

Produce compatible measurements, experimental classifier outputs and versioned label records for generated audio.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). Software acceptance is verified; independent acquisition and generated-domain classifier validation remain TASK-035/037. Full collection remains TASK-032.

## Implementation steps

1. Implement TASK-029 dataset/sidecar records without forcing synthetic audio through FSLD-only production identities.
2. Reuse MUSA acoustic computation where compatible and TASK-036 prediction interfaces; keep all native scores, nullable receipts, unsupported fields and errors.
3. Implement deterministic provisional/final label-state transitions and annotation imports under TASK-028 policy; preserve raw evidence and review history.
4. Verify audio/hash joins, cache invalidation, resume/failure isolation and bounded generated-style fixtures; leave classifier accuracy to TASK-037.

## Deliverables

- Produce compatible measurements, experimental classifier outputs and versioned label records for generated audio.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [x] Export descriptors with existing fields/units and distinct estimated versus annotated BPM; key stays unknown if unsupported.
- [x] Preserve exactly four role score keys, native instrument diagnostics, nullable decisions/receipts and explicit failure states.
- [x] Keep provisional predictions separate from independently supported final labels; prompts and classifier agreement never become reference truth.
- [x] Verify label-state replay, annotation import, hash joins, cache invalidation and failures; no engine/CLI indexing or retrieval ranking gate.

## Verification evidence

[Recorded experiment](../experiments/2026-11-09-generated-analysis.md): seven focused
and 285 total tests pass. Five real diagnostic originals processed with zero
failures; replay has five descriptor/five role cache hits and identical manifests.
Twenty measured and fifteen unresolved latest fields; no independent labels.
Frozen inputs, generation audio, production paths and primary collection unchanged.

## Blockers and next action

No implementation blocker. TASK-032 owns full collection; TASK-035/037 own resource
addenda, independent acquisition and validation. [PR #78](https://github.com/valeesGB/MUSA/pull/78) targets the roadmap
branch, remains open and unmerged; #61 stays open until merge.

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

- 2026-11-09: Implemented record-bundle analysis/review imports and frozen transitions; offline and five-clip real inference acceptance recorded.

- 2026-11-09 reconciliation: PR #78 merged into `roadmap/rm-003-generated-audio`; issue #61 closed as completed after GitHub readback. Earlier review-state snapshots are historical. Next: TASK-032 collection.
