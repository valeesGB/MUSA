# TASK-035: Prepare independent labeling of generated samples

| Field | Value |
| --- | --- |
| ID | TASK-035 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md) |
| Enables | [TASK-037](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/tasks/TASK-037-generated-classifier-validation.md) |
| Milestone | M5 |
| GitHub issue | [65](https://github.com/valeesGB/MUSA/issues/65) |

## Objective

Prepare blinded generated-audio annotation instructions, sampling and import fixtures for later labeling and validation.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). This task is
unstarted. Current edits change planning only; no experiment or collection starts
here. Compatible MUSA fields remain intact; external-benchmark validation and
retrieval comparison are outside the current deliverable. GitHub wording is not
yet synchronized with these local task records.

## Implementation steps

1. Freeze sampling across role intents, instrument/tempo conditions and every classifier disposition; record sampling counts/probabilities.
2. Prepare blinded audio IDs and an analysis identity map; hide prompts, requested attributes, model identities/scores and provisional decisions from annotators.
3. Define role-function/instrument distinctions, tempo/key uncertainty, ambiguous/multiple/unknown answers and disagreement review; validate import/provenance fixtures.

## Deliverables

- Prepare blinded generated-audio annotation instructions, sampling and import fixtures for later labeling and validation.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [ ] Prepare reproducible audio-based labeling materials across all four role intents and unknowns without classifier-selected positive-only sampling.
- [ ] Allow ambiguous/multiple/unknown labels and preserve original annotations and disagreements.
- [ ] Verify blinding, ID/audio hashes and import validation; no retrieval query/result pool is needed.
- [ ] Collect no annotations in this preparation task; TASK-037 owns actual independent labeling and generated-sound validation.

## Verification evidence

Not started. Documentation checks are not execution acceptance or measured
validation evidence. Record commands/outcomes in dated experiment notes.

## Blockers and next action

- Blockers: upstream task acceptance and applicable generation/annotation resources remain pending.
- Next action: complete dependencies, then freeze sampling across role intents, instrument/tempo conditions and every classifier disposition; record sampling counts/probabilities.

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
