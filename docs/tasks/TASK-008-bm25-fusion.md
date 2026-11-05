# TASK-008: Implement BM25 indexing and reciprocal rank fusion

| Field | Value |
| --- | --- |
| ID | TASK-008 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#8](https://github.com/valeesGB/MUSA/issues/8) |
| GitHub milestone | [RM-001 M4: Hybrid engine and CLI](https://github.com/valeesGB/MUSA/milestone/4) |
| GitHub labels | `roadmap:rm-001`, `area:retrieval` |
| Dependencies | [TASK-006](TASK-006-dense-retrieval.md), [TASK-007](TASK-007-strict-filters.md) |

## Objective

Implement BM25 indexing and reciprocal rank fusion for RM-001 milestone 4.

## Prerequisites and constraints

Linked dependencies have local acceptance evidence; their PRs remain unmerged. Its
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

- [x] BM25 indexes existing catalog text with documented tokenization and index configuration.
- [x] Only eligible candidates receive reproducible dense/lexical rankings and fused scores.
- [x] Fusion parameters and tie-breaking are documented decisions; all eligible candidates are ranked without unrecorded truncation.
- [x] Ties, empty lexical matches, strict filtering and repeatability are verified.

## Verification evidence

[Recorded verification](../experiments/2026-11-05-bm25-fusion.md): 158 tests pass;
read-only real proxy preserves 100/100 eligible bass rows and 400 OOV rows with
identical repeat traces. [Adopted specification](../design/lexical-fusion-v1.md).

## Blockers and next action

- Blockers: none for implementation acceptance. Prerequisite PRs #18/#20 remain open.
- [PR #21](https://github.com/valeesGB/MUSA/pull/21) is open for review against
  `main`, unmerged; issue #8 remains open until merge.
- Next action: review prerequisite PRs and this PR; TASK-009 engine/CLI.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Detailed resolution plan — 2026-11-05

1. Adopt catalog-specific `text_tags` only, Unicode casefold/alphanumeric tokens,
   no stemming/stopwords; document exact positive-IDF BM25 (k1=1.2, b=0.75).
2. Build immutable full-catalog lexical statistics; restrict scoring to eligible
   IDs after strict filters. Preserve zero-score rows and canonical ID ties.
3. Fuse complete eligible dense and lexical ranks using equal-weight RRF k=60,
   retaining scores/ranks for traceability; no branch truncation. Constraint-only
   requests use ID order outside ranking. Missing dense embeddings fail explicitly.
4. Verify formulas independently, empty/OOV tokens, ties, subset filtering,
   repeatability, invalid IDs and complete ranks; integrate verified TASK-006.
5. Run full suite and read-only proxy checks, record evidence and adoption, then
   commit/push and open the issue-linked PR with prerequisite PRs stated.
