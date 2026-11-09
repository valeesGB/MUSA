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
and [classifier design](../design/benchmark-classifiers-v2.md). TASK-028 is
complete; generator pinning belongs to TASK-030 and annotation resources to the
TASK-035/037 pre-acquisition addendum. Neither blocks these software contracts.
Production ingestion and classifier accuracy remain outside this deliverable.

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

[Design](../design/generated-contracts-v1.md) and
[dated verification](../experiments/2026-11-09-generated-contracts.md): 33 focused
checks and 222 full-suite tests pass. Frozen plan/protocol validation and
preservation diff pass. Source: `src/musa/generated/`; offline validator:
`scripts/validate_generated_contracts.py`. Software acceptance is complete;
[PR #75](https://github.com/valeesGB/MUSA/pull/75) targets `roadmap/rm-003-generated-audio` and is open, unmerged. No generated labels are validated.

## Blockers and next action

- Contract blockers: none. TASK-028 is complete; resource gates remain with execution owners.
- Next: review this task PR, then TASK-030/031 implementation. Keep #59 open until merge.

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

- 2026-11-09: Implemented and verified standalone generated contracts; software acceptance complete, PR review pending.
