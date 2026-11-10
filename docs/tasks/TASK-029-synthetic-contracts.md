# TASK-029: Define generated-sample and label contracts

| Field | Value |
| --- | --- |
| ID | TASK-029 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-028](TASK-028-synthetic-protocol.md) |
| Enables | [TASK-030](TASK-030-audio-generation.md), [TASK-031](TASK-031-audio-screening.md) |
| Milestone | M2 |
| GitHub issue | [59](https://github.com/valeesGB/MUSA/issues/59) |

## Objective

Define source-aware dataset identities, label states and provenance records for artificial samples while retaining compatible MUSA fields.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). TASK-028's frozen protocol and plan release this contract task. Generator
configuration remains unbound until TASK-030; annotation resources remain deferred
to TASK-035/037. Neither blocks schema implementation. Production ingestion and
retrieval comparisons remain outside this deliverable.

## Implementation steps

1. Specify generation requests, attempts, immutable audio, descriptors, prediction sidecars, annotations, review decisions and final labels.
2. Use source-aware synthetic IDs and audio hashes; preserve FSLD records separately. A dataset-side schema is sufficient; production Sample/Membership migration and engine ingestion are deferred.
3. Represent per-field value/null, label source, provisional/silver/independent/unresolved state, eligibility, evidence/policy and version history.
4. Validate success, missing-label, ambiguity, rejection, failure, hash disagreement and invalid-provenance fixtures.

## Deliverables

- Define source-aware dataset identities, label states and provenance records for artificial samples while retaining compatible MUSA fields.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [x] Retain compatible role/BPM/key/acoustic fields, units and prediction semantics; do not fabricate FSLD IDs or fill unknown roles.
- [x] Keep requested, measured, predicted, independent and final labels separate with exact joins and immutable hashes.
- [x] Record all attempts/failures and field-level eligibility; preserve disagreements and superseded provisional labels.
- [x] Verify schema round trips, portable paths and current FSLD artifact preservation; production retrieval integration is not an acceptance requirement.

## Verification evidence

[Dated verification](../experiments/2026-11-09-generated-contracts.md) records
contract tests, full suite, frozen receipts and artifact preservation checks.
[Contract specification](../datasets/generated-contracts-v1.md) owns the API,
schemas, fixtures and offline command. [PR #76](https://github.com/valeesGB/MUSA/pull/76) targets `roadmap/rm-003-generated-audio`; open for review, unmerged. Issue #59 remains open.

## Blockers and next action

- Contract implementation has no blockers. No generated audio or acquired labels.
- Next: TASK-030 pins generator/resources and implements execution; TASK-031
  integrates screening. TASK-035/037 own resource verification and acquisition.


## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[compatible fields](../design/retrieval-contracts-v1.md),
[classifier design](../design/benchmark-classifiers-v2.md),
[experiment index](../experiments/index.md).

## PR #76 integration

Merged PR #75 supplies the record-bundle API; PR #76 adds the separate inventory
API. Conflict resolution preserves both formats and their validators. Inventory
models live in `musa.generated.inventory_models`; existing bundle exports remain
compatible. PR #76 remains open and unmerged.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.
- 2026-11-09: Refocused on artificial-sample generation, labeling and validation;
  current milestone/dependencies replace earlier retrieval-oriented acceptance.

- 2026-11-09: Implemented standalone generated contracts and offline validation; acceptance evidence linked above.
