# TASK-009: Expose retrieval through a reusable engine and CLI

| Field | Value |
| --- | --- |
| ID | TASK-009 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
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

- [x] Python and CLI interfaces accept equivalent structured queries and return equivalent ranked results.
- [x] JSON output validates against the result contract and includes useful constraint/failure diagnostics.
- [x] Runnable proxy examples document semantic, constrained and impossible requests.
- [x] Invalid input and incompatible/missing artifact errors are actionable and verified.

## Verification evidence

[Verification](../experiments/2026-11-05-engine-cli.md): 161 passing tests;
real 400-loop CPU semantic/constrained/impossible requests; exact fresh-process
Python/CLI Response equality. Strict constraints and actionable failures verified.
[PR #22](https://github.com/valeesGB/MUSA/pull/22) is open against `main`,
unmerged, with `Closes #9`; issue #9 remains open until merge. Prerequisite
PRs #18, #20 and #21 are listed for review.

## Blockers and next action

- Blockers: none for implementation acceptance; prerequisite PRs remain under review.
- Next action: review the issue-linked PR, then run TASK-011 proxy evaluation.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Detailed resolution plan — 2026-11-05

1. Compose the validated dense bundle, optional validated descriptors, strict
   filtering and complete hybrid ranks in a reusable engine. Preserve Query and
   Response contracts and apply top_k once after ranking.
2. Expose separate encode_query and retrieve(query_vector=...) calls for reuse
   and evaluation timing; validate encoder compatibility once.
3. Add JSON-file/stdin CLI with clean Response stdout and actionable JSON stderr;
   support strict dense-only ranking without relaxing any constraints.
4. Verify synthetic Python/CLI equality, malformed queries, missing/incompatible
   artifacts/checkpoint/audio, diagnostics and final truncation. Run real proxy
   semantic, constrained and impossible examples using the pinned CPU encoder.
5. Record design and measured evidence, update task/status/index, run tests,
   commit/push and open a main PR linking issue #9 and prerequisite PRs.
