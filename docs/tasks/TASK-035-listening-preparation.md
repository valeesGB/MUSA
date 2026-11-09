# TASK-035: Prepare independent labeling of generated samples

| Field | Value |
| --- | --- |
| ID | TASK-035 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md) |
| Enables | Optional future independent-listening work; no active RM-003 dependency |
| Milestone | Historical M5 preparation; outside current completion path |
| GitHub issue | [65](https://github.com/valeesGB/MUSA/issues/65), open pending PR review |
| Pull request | [#80](https://github.com/valeesGB/MUSA/pull/80), open/unmerged against `roadmap/rm-003-generated-audio` |

## Current disposition

Completed optional research, preserved with its original acceptance evidence.
Current RM-003 uses prompt-derived labels and automatic coherence; this task is
not a prerequisite for TASK-037/038 or release. No further annotation/review
machinery is required. The original resource gates below apply only if optional
independent listening is explicitly resumed.

## Objective

Prepare blinded generated-audio annotation instructions, sampling and import fixtures for later labeling and validation.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). Preparation is
implemented and verified in the [design](../design/generated-listening-v1.md) and
[verification record](../experiments/2026-11-09-listening-preparation.md).
Compatible MUSA fields remain intact; external-benchmark validation and retrieval
comparison are outside this deliverable.

## Implementation steps

1. Freeze sampling across role intents, instrument/tempo conditions and every classifier disposition; record sampling counts/probabilities.
2. Prepare blinded audio IDs and an analysis identity map; hide prompts, requested attributes, model identities/scores and provisional decisions from annotators.
3. Define role-function/instrument distinctions, tempo/key uncertainty, ambiguous/multiple/unknown answers and disagreement review; validate import/provenance fixtures.

## Deliverables

- Prepare blinded generated-audio annotation instructions, sampling and import fixtures for later labeling and validation.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [x] Prepare reproducible census materials across all four intents and unknowns; each usable original has inclusion probability 1.
- [x] Allow ambiguous/multiple/unknown labels and explicit per-role present/absent/unknown observations; preserve source responses and disagreement evidence.
- [x] Verify blinding, opaque IDs, audio hashes, response validation and synthetic imports; no retrieval query/result pool is used.
- [x] Acquired no annotations. Historical acquisition ownership is superseded by
  the current prompt-coherence roadmap; no independent collection is scheduled.

## Verification evidence

Preparation acceptance evidence is recorded in
[2026-11-09-listening-preparation.md](../experiments/2026-11-09-listening-preparation.md).
No acquired annotations or classifier-validation evidence is claimed.

## Blockers and next action

- Blockers for this preparation task: none. Listener/resource approval remains a gate before acquisition.
- Next action: none under current scope; retain artifacts for optional future work.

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
- 2026-11-09: Implemented the blinded 48-clip census package, response/import
  contract, synthetic review fixtures and unapproved resource addendum. No real
  responses were collected. [PR #80](https://github.com/valeesGB/MUSA/pull/80)
  is open for review; issue #65 remains open until merge.

- 2026-11-09: User-approved cleanup removes independent-label research and optional
  diagnostics from the active path; TASK-038/#82 owns implementation and timbre-gap resolution.
