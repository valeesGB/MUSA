# TASK-012: Extract, index, and evaluate the full FSLD library

| Field | Value |
| --- | --- |
| ID | TASK-012 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#12](https://github.com/valeesGB/MUSA/issues/12) |
| GitHub milestone | [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) |
| GitHub labels | `roadmap:rm-001`, `area:data`, `area:embeddings`, `area:evaluation` |
| Dependencies | [TASK-011](TASK-011-proxy-evaluation.md) |

## Objective

Extract, index, and evaluate the full FSLD library for RM-001 milestone 5.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Run frozen extraction and indexing over the audited full catalog.
2. Verify completeness, failures and portable artifact alignment.
3. Repeat the frozen evaluation and document any deviations and comparability limits.

## Deliverables

- Run frozen extraction and indexing over the audited full catalog.
- Verify completeness, failures and portable artifact alignment.
- Repeat the frozen evaluation and document any deviations and comparability limits.

## Acceptance criteria

- [x] The audited full library uses the frozen proxy pipeline with portable, resumable extraction artifacts.
- [x] Completeness, failures, ID alignment, hashes and imported artifact validity are reported.
- [x] The same benchmark configurations and outputs are produced for the full library.
- [x] Any deviations from proxy settings are explained, versioned and assessed for comparability.

## Verification evidence

- **Test suite**: 175 tests pass; benchmark freeze validation passes.
- **Preflight & Artifact Verification**: All 9,486 members preflighted and validated.
  Extracted 9,486 acoustic descriptor rows (9,485 successful fields, 1 explicit failure `fsld:395035` with 0 audio frames)
  and 9,485 dense embeddings (shape `[9485, 512]`, float32, 1 explicit failure `fsld:395035`).
  `scripts/verify_full_artifacts.py` verified imported bundles without cache dependencies;
  hashes and configurations match proxy scaling freeze exactly.
- **Frozen Benchmark Execution**: Evaluated all 5 configurations across 14 queries (70 warm groups, 350 cold runs).
  Strict configurations (B, D, D-no-BM25) achieve 100% returned compliance (49/49 slots) and 2/2 expected-empty control accuracy.
  Dense retrieval scales from 0.68 ms to 10.42 ms median; full hybrid filtering scales to 1.72 s warm median.
  See detailed report in [full-library evaluation experiment](../experiments/2026-11-05-full-library-evaluation.md)
  and committed artifacts in `docs/experiments/artifacts/full-evaluation-v1/`.

## Blockers and next action

- Blockers: none.
- Next action: review PR; proceed with TASK-013 reproducibility instructions and final retrieval report.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Completed full-library extraction, artifact validation, frozen evaluation, and documentation.
- 2026-11-05: Created during RM-001 issue decomposition.
