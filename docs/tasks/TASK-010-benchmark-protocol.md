# TASK-010: Freeze the automatic benchmark and ablation protocol

| Field | Value |
| --- | --- |
| ID | TASK-010 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#10](https://github.com/valeesGB/MUSA/issues/10) |
| GitHub milestone | [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) |
| GitHub labels | `roadmap:rm-001`, `area:evaluation` |
| Dependencies | [TASK-003](TASK-003-retrieval-contracts.md) |

## Objective

Freeze the automatic benchmark and ablation protocol for RM-001 milestone 5.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Use the audited eligibility policy and contracts to define query categories and labels.
2. Specify configurations and aggregation, missing-result and latency policies.
3. Version and freeze the protocol before final runs, recording development-only tuning.

## Deliverables

- Use the audited eligibility policy and contracts to define query categories and labels.
- Specify configurations and aggregation, missing-result and latency policies.
- Version and freeze the protocol before final runs, recording development-only tuning.

## Acceptance criteria

- [ ] Versioned, separate development/evaluation query sets cover role-only, semantic, BPM, key, acoustic, combined and impossible requests in English.
- [ ] A–D and D without BM25 have executable definitions, including baseline ordering and supported constraints.
- [ ] Metrics specify denominators, missing labels, fewer-than-k and empty results, eligible subsets, coverage and failures.
- [ ] Encoding/retrieval latency procedures define cold/warm runs, repetitions, median/p95 and environment capture.
- [ ] Protocol is frozen before final evaluation; filter compliance is separate from independent annotation validity and perceived relevance is not claimed.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then use the audited eligibility policy and contracts to define query categories and labels.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
