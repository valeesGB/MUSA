# TASK-006: Build resumable embedding extraction and exact dense retrieval

| Field | Value |
| --- | --- |
| ID | TASK-006 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#6](https://github.com/valeesGB/MUSA/issues/6) |
| GitHub milestone | [RM-001 M3: Dense retrieval](https://github.com/valeesGB/MUSA/milestone/3) |
| GitHub labels | `roadmap:rm-001`, `area:embeddings`, `area:retrieval` |
| Dependencies | [TASK-005](TASK-005-clap-validation.md) |

## Objective

Build resumable embedding extraction and exact dense retrieval for RM-001 milestone 3.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Implement resumable extraction using the frozen encoder manifest.
2. Validate alignment, dimensions, hashes and import compatibility.
3. Implement exact cosine search and verify ranking, ties and resumed extraction.

## Deliverables

- Implement resumable extraction using the frozen encoder manifest.
- Validate alignment, dimensions, hashes and import compatibility.
- Implement exact cosine search and verify ranking, ties and resumed extraction.

## Acceptance criteria

- [ ] Proxy embeddings align with ordered sample IDs and audio/config hashes, with explicit extraction failures.
- [ ] Interrupted extraction resumes safely and rejects stale or incompatible artifacts.
- [ ] Normalized cosine search over an exact in-memory matrix returns deterministic ranks, scores and valid paths.
- [ ] Transferred artifacts validate and work locally with the compatible query encoder.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then implement resumable extraction using the frozen encoder manifest.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
