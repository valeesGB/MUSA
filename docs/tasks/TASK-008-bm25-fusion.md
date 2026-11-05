# TASK-008: Implement BM25 indexing and reciprocal rank fusion

| Field | Value |
| --- | --- |
| ID | TASK-008 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#8](https://github.com/valeesGB/MUSA/issues/8) |
| GitHub milestone | [RM-001 M4: Hybrid engine and CLI](https://github.com/valeesGB/MUSA/milestone/4) |
| GitHub labels | `roadmap:rm-001`, `area:retrieval` |
| Dependencies | [TASK-006](TASK-006-dense-retrieval.md), [TASK-007](TASK-007-strict-filters.md) |

## Objective

Implement BM25 indexing and reciprocal rank fusion for RM-001 milestone 4.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Document lexical fields, tokenization and adopted BM25/RRF settings.
2. Build lexical indexing and fuse dense/lexical ranks after eligibility filtering.
3. Verify score traces, ties, empty matches and deterministic filtered results.

## Deliverables

- Document lexical fields, tokenization and adopted BM25/RRF settings.
- Build lexical indexing and fuse dense/lexical ranks after eligibility filtering.
- Verify score traces, ties, empty matches and deterministic filtered results.

## Acceptance criteria

- [ ] BM25 indexes existing catalog text with documented tokenization and index configuration.
- [ ] Only eligible candidates receive reproducible dense/lexical rankings and fused scores.
- [ ] Fusion parameters and tie-breaking are documented decisions; all eligible candidates are ranked without unrecorded truncation.
- [ ] Ties, empty lexical matches, strict filtering and repeatability are verified.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then document lexical fields, tokenization and adopted BM25/RRF settings.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
