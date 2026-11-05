# TASK-005: Validate CLAP on the external GPU and freeze encoder settings

| Field | Value |
| --- | --- |
| ID | TASK-005 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#5](https://github.com/valeesGB/MUSA/issues/5) |
| GitHub milestone | [RM-001 M3: Dense retrieval](https://github.com/valeesGB/MUSA/milestone/3) |
| GitHub labels | `roadmap:rm-001`, `area:embeddings` |
| Dependencies | [TASK-003](TASK-003-retrieval-contracts.md) |

## Objective

Validate CLAP on the external GPU and freeze encoder settings for RM-001 milestone 3.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Inspect external GPU capabilities and candidate CLAP checkpoint requirements.
2. Run reproducible text/audio smoke tests and document adopted settings.
3. Export a manifest and verify local text-encoder compatibility.

## Deliverables

- Inspect external GPU capabilities and candidate CLAP checkpoint requirements.
- Run reproducible text/audio smoke tests and document adopted settings.
- Export a manifest and verify local text-encoder compatibility.

## Acceptance criteria

- [ ] Checkpoint identity, environment, dependencies and preprocessing are recorded from the external GPU smoke test.
- [ ] English text and audio encoding smoke tests verify dimensions, finite values and normalization policy.
- [ ] A portable manifest captures encoder settings, sample identity and compatibility requirements for local query encoding.
- [ ] Checkpoint and preprocessing choices are justified with evidence; unresolved compatibility is recorded explicitly.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then inspect external GPU capabilities and candidate CLAP checkpoint requirements.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
