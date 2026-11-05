# TASK-007: Implement strict catalog and acoustic filters

| Field | Value |
| --- | --- |
| ID | TASK-007 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#7](https://github.com/valeesGB/MUSA/issues/7) |
| GitHub milestone | [RM-001 M4: Hybrid engine and CLI](https://github.com/valeesGB/MUSA/milestone/4) |
| GitHub labels | `roadmap:rm-001`, `area:retrieval` |
| Dependencies | [TASK-004](TASK-004-acoustic-descriptors.md) |

## Objective

Implement strict catalog and acoustic filters for RM-001 milestone 4.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Implement candidate eligibility using contract-defined provenance and missing-value rules.
2. Add acoustic bounds and explicit tempo-option handling.
3. Verify boundaries, missing annotations, impossible requests and diagnostics.

## Deliverables

- Implement candidate eligibility using contract-defined provenance and missing-value rules.
- Add acoustic bounds and explicit tempo-option handling.
- Verify boundaries, missing annotations, impossible requests and diagnostics.

## Acceptance criteria

- [ ] Role, BPM, exact-key and acoustic constraints obey the adopted query contract without silent relaxation.
- [ ] Missing values, inclusive/exclusive boundaries, invalid inputs and impossible requests have verified behavior and diagnostics.
- [ ] Annotated versus estimated BPM selection preserves provenance.
- [ ] Optional half/double-tempo matching is explicit and tested separately from default matching.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then implement candidate eligibility using contract-defined provenance and missing-value rules.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
