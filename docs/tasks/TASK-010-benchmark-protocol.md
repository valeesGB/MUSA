# TASK-010: Freeze the automatic benchmark and ablation protocol

| Field | Value |
| --- | --- |
| ID | TASK-010 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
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

- [x] Versioned, separate development/evaluation query sets cover role-only, semantic, BPM, key, acoustic, combined and impossible requests in English.
- [x] A–D and D without BM25 have executable definitions, including baseline ordering and supported constraints.
- [x] Metrics specify denominators, missing labels, fewer-than-k and empty results, eligible subsets, coverage and failures.
- [x] Encoding/retrieval latency procedures define cold/warm runs, repetitions, median/p95 and environment capture.
- [x] Protocol is frozen before final evaluation; filter compliance is separate from independent annotation validity and perceived relevance is not claimed.

## Verification evidence

Acceptance is backed by the [protocol verification](../experiments/2026-11-05-benchmark-freeze.md): 136 tests, 28 schema-validated requests, all seven categories per split, lock tamper detection and metric/ranking edge tests. [Frozen protocol](../../benchmarks/v1/protocol.md) supplies executable configuration definitions and timing/denominator rules.

## Blockers and next action

- Blockers: none for protocol acceptance; final retrieval depends on TASK-009.
- Next action: review linked PR; execute TASK-011 using the verified freeze.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Resolution plan — 2026-11-05 (saved before implementation)

1. Adopt a compact, balanced 14-query development and 14-query held-out evaluation
   suite (two per required category), without using retrieval outcomes to select it.
2. Implement strict validation through Query v1, disjoint IDs/payloads, category
   checks, executable configuration projection/ranking, and a content-hash lock.
3. Freeze precise micro/macro metric denominators, conservative annotation
   eligibility, unsupported-constraint accounting and failure/empty policies.
4. Specify separate cold/warm encoding/retrieval timing with environment capture.
5. Test negative schemas, split leakage, ranking and freeze tampering; validate
   and lock the suite before any final retrieval runs. Publish scoped PR with
   evidence; final retrieval comparisons remain TASK-011/012.

## Publication and review

Implementation commit `8d3d51d` pushed on `issue-10-benchmark`.
[PR #19](https://github.com/valeesGB/MUSA/pull/19) is open against main with
`Closes #10`; unmerged, issue #10 remains open until merge. Acceptance means
protocol readiness, not completion of TASK-011/012 evaluation.
