# TASK-032: Generate and audit artificial audio samples

| Field | Value |
| --- | --- |
| ID | TASK-032 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-028](TASK-028-synthetic-protocol.md), [TASK-030](TASK-030-audio-generation.md), [TASK-031](TASK-031-audio-screening.md) |
| Enables | [TASK-035](TASK-035-listening-preparation.md), [TASK-037](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-037-generated-classifier-validation.md), [TASK-034](TASK-034-synthetic-report.md) |
| Milestone | M4 |
| GitHub issue | [62](https://github.com/valeesGB/MUSA/issues/62) |

## Objective

Execute the fixed attempt budget and audit generated audio, provisional labels and every failure before independent validation.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). Collection execution and audit are complete on the issue branch. Compatible fields
remain intact; external-benchmark validation and retrieval comparison are outside
this deliverable. Independent annotation acquisition remains TASK-035/037.

## Implementation steps

1. Preflight the generator, frozen protocol and dataset/measurement pipeline; independent validation labels are acquired later.
2. Execute all attempts with resumable provenance. Export all technically usable audio and accepted/uncertain/rejected semantic dispositions.
3. Audit hashes, duplicates/specification groups, duration/decoding integrity, generation errors and per-field provisional coverage; hand the inventory to TASK-035/037.

## Deliverables

- Execute the fixed attempt budget and audit generated audio, provisional labels and every failure before independent validation.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [x] Account for every frozen attempt and preserve failures without silent replacements.
- [x] Export all technically usable audio regardless of classifier disposition, with generation intent and provisional labels separate.
- [x] Audit audio/hash/group integrity, duplicate counts, requested versus observed/unknown fields and attrition.
- [x] Provide a complete immutable inventory for later labeling/validation; no production engine import or classifier-accuracy pass is required to complete generation.

## Verification evidence

[Recorded collection and reproducibility evidence](../experiments/2026-11-09-generated-collection.md)
includes the versioned audit, final manifest binding, replay checks and checksummed
read-only bundle archive outside Git. All 48 attempts are terminal and every usable
original is included; numerical measurements and experimental scores remain separate
from requested conditions and independent labels.

## Blockers and next action

- Collection blockers: none. Independent resources/validation remain deferred to TASK-035/037.
- Next action: review the collection PR; prepare blinded independent labeling under TASK-035.
- Delivery: [PR #79](https://github.com/valeesGB/MUSA/pull/79) (open, unmerged) against `roadmap/rm-003-generated-audio`; #62 remains open until merge.


## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[compatible fields](../design/retrieval-contracts-v1.md),
[classifier design](../design/benchmark-classifiers-v2.md),
[experiment index](../experiments/index.md).

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.

- 2026-11-09: Retain compatible fields; classifier accuracy validation moves to
  generated sounds in TASK-037 after generation, with no external-benchmark gate.
- 2026-11-09: Refocused on artificial-sample generation, labeling and validation;
  current milestone/dependencies replace earlier retrieval-oriented acceptance.

- 2026-11-09: Executed frozen collection, audited all outcomes and retained immutable snapshot; M4 acceptance evidence recorded.
