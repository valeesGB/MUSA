# TASK-009: Expose retrieval through a reusable engine and CLI

| Field | Value |
| --- | --- |
| ID | TASK-009 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#9](https://github.com/valeesGB/MUSA/issues/9) |
| GitHub milestone | [RM-001 M4: Hybrid engine and CLI](https://github.com/valeesGB/MUSA/milestone/4) |
| GitHub labels | `roadmap:rm-001`, `area:retrieval`, `area:cli` |
| Dependencies | [TASK-008](TASK-008-bm25-fusion.md) |

## Objective

Expose retrieval through a reusable engine and CLI for RM-001 milestone 4.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Expose reusable engine entry points and a structured-query CLI.
2. Implement JSON serialization and useful errors/diagnostics.
3. Verify Python/CLI equivalence and document runnable proxy examples.

## Deliverables

- Expose reusable engine entry points and a structured-query CLI.
- Implement JSON serialization and useful errors/diagnostics.
- Verify Python/CLI equivalence and document runnable proxy examples.

## Acceptance criteria

- [ ] Python and CLI interfaces accept equivalent structured queries and return equivalent ranked results.
- [ ] JSON output validates against the result contract and includes useful constraint/failure diagnostics.
- [ ] Runnable proxy examples document semantic, constrained and impossible requests.
- [ ] Invalid input and incompatible/missing artifact errors are actionable and verified.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then expose reusable engine entry points and a structured-query CLI.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
