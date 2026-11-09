# TASK-034: Release automatically assessed artificial samples and evidence

| Field | Value |
| --- | --- |
| ID | TASK-034 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md), [TASK-037](TASK-037-generated-classifier-validation.md), [TASK-038](TASK-038-prompt-coherence.md) |
| Enables | none |
| Milestone | M6 |
| GitHub issue | [64](https://github.com/valeesGB/MUSA/issues/64) |

## Objective

Publish the reproducible prompt-labeled collection with automatic audio–prompt
coherence results, technical integrity evidence and explicit per-field coverage.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). This task is
unstarted. Current edits change planning only; no experiment or collection starts
here. Compatible MUSA fields remain intact; external-benchmark validation and
retrieval comparison are outside the current deliverable. The [automatic assessment amendment](../evaluation/generated-automatic-assessment-v1.md)
retains its technical meaning. The current [roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
adds TASK-038 coherence assessment as a release dependency; no human acquisition gate.

## Implementation steps

1. Reconcile every attempt, original audio, prompt-derived label, measured descriptor,
   experimental score and separate coherence outcome. Preserve request provenance and
   distinguish existing unresolved classifier labels from supplied prompt labels.
2. Reproduce TASK-038 duration/BPM comparisons and requested-role score/rank/margin
   summaries and TASK-038 timbre feasibility/scoring results, with unchecked coverage,
   failures and mismatches retained. Key metadata is not_requested; existing acoustic
   descriptors are optional diagnostics.
3. Publish versioned manifests, artifact locations, exact uv commands, environments/seeds/hashes and access/license notes; keep large audio outside Git.

## Deliverables

- Publish the reproducible prompt-labeled collection with automatic audio–prompt
  coherence results, technical integrity evidence and explicit per-field coverage.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [ ] Reproduce all generation and labeling counts from immutable artifacts and record exact commands/configurations.
- [ ] Export versioned prompt-derived labels with exact request/audio provenance,
  separate measurements/scores/coherence states, policy hashes and unchecked fields.
- [ ] Include completed TASK-038 coherence reports and technical integrity reports;
  reconcile counts and state timbre coverage/limits, unrequested key and unassessed
  independent musical/classifier accuracy.
- [ ] Preserve prior studies and source artifacts; completion requires no A/B/C/D, FIGMA or retrieval-quality evaluation.

## Verification evidence

Not started. Documentation checks are not execution acceptance or measured
validation evidence. Record commands/outcomes in dated experiment notes.

## Blockers and next action

- Blockers: TASK-038 coherence implementation/evidence and release access/license
  decisions remain pending.
- Next action: complete TASK-038, then package prompt labels, coherence outputs
  and technical evidence with reproducible access instructions.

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

- 2026-11-09: Amendment v1 adds measurements, experimental scores and unresolved
  fields to release; reference metrics remain not_assessed/no_independent_reference.

- 2026-11-09: User clarified prompt-derived labels and audio coherence as the goal;
  TASK-038 is now a release prerequisite. Existing technical audit alone is insufficient.

- 2026-11-09: User-approved cleanup removes independent-label research and optional
  diagnostics from the active path; TASK-038/#82 owns implementation and timbre-gap resolution.
