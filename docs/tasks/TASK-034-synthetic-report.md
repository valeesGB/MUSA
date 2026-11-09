# TASK-034: Release labeled artificial samples and validation evidence

| Field | Value |
| --- | --- |
| ID | TASK-034 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md), [TASK-037](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/tasks/TASK-037-generated-classifier-validation.md) |
| Enables | none |
| Milestone | M6 |
| GitHub issue | [64](https://github.com/valeesGB/MUSA/issues/64) |

## Objective

Publish reproducible dataset artifacts, final label inventories and generated-sound validation evidence independently of retrieval experiments.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). This task is
unstarted. Current edits change planning only; no experiment or collection starts
here. Compatible MUSA fields remain intact; external-benchmark validation and
retrieval comparison are outside the current deliverable. GitHub wording is not
yet synchronized with these local task records.

## Implementation steps

1. Reconcile the attempt ledger, generated audio inventory, predictions, independent annotations and final field-level labels.
2. Reproduce classifier/sample validation summaries, support/coverage, failures, disagreement, uncertainty and unresolved labels.
3. Publish versioned manifests, artifact locations, exact uv commands, environments/seeds/hashes and access/license notes; keep large audio outside Git.

## Deliverables

- Publish reproducible dataset artifacts, final label inventories and generated-sound validation evidence independently of retrieval experiments.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [ ] Reproduce all generation and labeling counts from immutable artifacts and record exact commands/configurations.
- [ ] Export versioned final labels with source, validation state, field eligibility, evidence/policy and unknown/disagreement handling.
- [ ] Report generated-sound validation metrics/support/coverage and remaining limits separately from numerical measurements or prompt compliance.
- [ ] Preserve prior studies and source artifacts; completion requires no A/B/C/D, FIGMA or retrieval-quality evaluation.

## Verification evidence

Not started. Documentation checks are not execution acceptance or measured
validation evidence. Record commands/outcomes in dated experiment notes.

## Blockers and next action

- Blockers: upstream task acceptance and applicable generation/annotation resources remain pending.
- Next action: complete dependencies, then reconcile the attempt ledger, generated audio inventory, predictions, independent annotations and final field-level labels.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[compatible fields](../design/retrieval-contracts-v1.md),
[classifier design](../design/benchmark-classifiers-v2.md),
[experiment index](../experiments/index.md).

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.
- 2026-11-09: Refocused on artificial-sample generation, labeling and validation;
  current milestone/dependencies replace earlier retrieval-oriented acceptance.
