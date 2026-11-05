# TASK-011: Run and document proxy evaluation

| Field | Value |
| --- | --- |
| ID | TASK-011 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#11](https://github.com/valeesGB/MUSA/issues/11) |
| GitHub milestone | [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) |
| GitHub labels | `roadmap:rm-001`, `area:evaluation` |
| Dependencies | [TASK-009](TASK-009-engine-cli.md), [TASK-010](TASK-010-benchmark-protocol.md) |

## Objective

Run and document proxy evaluation for RM-001 milestone 5.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Validate proxy artifacts and benchmark version.
2. Run all configurations and produce machine-readable outputs and a dated report.
3. Inspect failures and freeze the configuration used for full-library scaling.

## Deliverables

- Validate proxy artifacts and benchmark version.
- Run all configurations and produce machine-readable outputs and a dated report.
- Inspect failures and freeze the configuration used for full-library scaling.

## Acceptance criteria

- [ ] Reproducible proxy reports compare A–D and D without BM25 using the frozen protocol.
- [ ] Reports include compliance, eligible annotation-based checks, coverage, empty results, failures and separate encoding/retrieval latency.
- [ ] Commands, revision, input/artifact versions, parameters and environment are recorded.
- [ ] Configuration is frozen for scaling, with uncertainty and annotation limits explicit and no required predetermined improvement.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then validate proxy artifacts and benchmark version.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Saved implementation plan — 2026-11-05

1. Integrate frozen TASK-010 benchmark and verified TASK-009 engine.
2. Implement reusable proxy/full adapter, original-request metrics, raw latency
   worker protocol and frozen input provenance; test hand-calculated cases.
3. Validate all proxy artifacts and controls; execute exact frozen cold/warm CPU
   protocol with real CLAP, retain machine-readable evidence.
4. Freeze identical full-run settings, document commands/limits and acceptance,
   publish linked PR without merging dependencies.

TASK-009 verified revision remains pending; final evaluation waits for it.
