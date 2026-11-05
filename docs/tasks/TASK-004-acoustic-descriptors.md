# TASK-004: Implement cached acoustic descriptor extraction

| Field | Value |
| --- | --- |
| ID | TASK-004 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#4](https://github.com/valeesGB/MUSA/issues/4) |
| GitHub milestone | [RM-001 M2: Acoustic descriptors](https://github.com/valeesGB/MUSA/milestone/2) |
| GitHub labels | `roadmap:rm-001`, `area:audio-features` |
| Dependencies | [TASK-003](TASK-003-retrieval-contracts.md) |

## Objective

Implement cached acoustic descriptor extraction for RM-001 milestone 2.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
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

- [ ] Every proxy loop has BPM estimates, chroma summaries, LFER, spectral centroid and mean RMS, or an explicit failure record.
- [ ] Preprocessing, parameters, units, audio hashes and configuration identities are recorded; raw audio is preserved.
- [ ] Cache reuse, changed audio/config invalidation and reruns are verified.
- [ ] Synthetic signal behavior, missing/corrupt audio and numerical edge cases have focused verification.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then define and document descriptor computations and units.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
