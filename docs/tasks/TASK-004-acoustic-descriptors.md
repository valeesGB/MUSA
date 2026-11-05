# TASK-004: Implement cached acoustic descriptor extraction

| Field | Value |
| --- | --- |
| ID | TASK-004 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#4](https://github.com/valeesGB/MUSA/issues/4) |
| GitHub milestone | [RM-001 M2: Acoustic descriptors](https://github.com/valeesGB/MUSA/milestone/2) |
| GitHub labels | `roadmap:rm-001`, `area:audio-features` |
| Dependencies | [TASK-003](TASK-003-retrieval-contracts.md) |

## Objective

Implement cached acoustic descriptor extraction for RM-001 milestone 2.

## Prerequisites and constraints

TASK-003 contracts are merged through PR #15. RM-001 is active; the user
adopted the fixed CPU baseline documented in the design and decisions.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Define and document descriptor computations and units.
2. Implement extraction, failure records and hash/config cache keys.
3. Run the proxy extraction and verify cache reuse and invalidation.

## Deliverables

- Define and document descriptor computations and units.
- Implement extraction, failure records and hash/config cache keys.
- Run the proxy extraction and verify cache reuse and invalidation.

## Acceptance criteria

- [x] Every proxy loop has BPM estimates, chroma summaries, LFER, spectral centroid and mean RMS, or an explicit failure record.
- [x] Preprocessing, parameters, units, audio hashes and configuration identities are recorded; raw audio is preserved.
- [x] Cache reuse, changed audio/config invalidation and reruns are verified.
- [x] Synthetic signal behavior, missing/corrupt audio and numerical edge cases have focused verification.

## Verification evidence

[Acceptance evidence](../experiments/2026-11-05-acoustic-descriptors.md): 104 tests
pass; two valid, byte-identical 400-row proxy artifacts; 400 computations then
400 cache hits/zero computations; zero field failures; all 400 source hashes
rechecked unchanged. [Baseline](../design/acoustic-descriptors-v1.md) records
units, preprocessing, configuration and failure/cache rules.

## Blockers and next action

- Blockers: none. Implementation acceptance complete; [PR #16](https://github.com/valeesGB/MUSA/pull/16) is open for review.
- Next action: review the delivery PR; continue TASK-005 and TASK-010.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

- 2026-11-05: Implemented fixed librosa 0.11.0 baseline and verified all acceptance criteria.

## Pull request publication

Implementation commit `4ceaab8` is pushed on `issue-4-acoustic-descriptors`.
[PR #16](https://github.com/valeesGB/MUSA/pull/16) targets `main` and contains
`Closes #4`. It is open for review; issue #4 remains open until merge.
The branch starts from merged PR #15. No merge was performed by this task.
