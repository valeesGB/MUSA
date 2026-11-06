# Task registry

See [memory conventions](../README.md) and the [task template](../templates/task.md).
IDs are permanent. Dependencies refer to task IDs; use `none` when absent.

| ID | Title | Parent roadmap | Status | Dependencies | Updated | Record |
| --- | --- | --- | --- | --- | --- | --- |
| TASK-001 | Audit FSLD catalogs and annotation provenance | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | none | 2026-11-05 | [Task](TASK-001-catalog-audit.md) · [Issue #2](https://github.com/valeesGB/MUSA/issues/2) |
| TASK-002 | Make docs a navigable research knowledge base | none | done | none | 2026-11-05 | [Task](TASK-002-docs-knowledge-base.md) |
| TASK-003 | Define retrieval query, result, and artifact contracts | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-001 | 2026-11-05 | [Task](TASK-003-retrieval-contracts.md) · [Issue #3](https://github.com/valeesGB/MUSA/issues/3) · [PR #15](https://github.com/valeesGB/MUSA/pull/15) (merged) |
| TASK-004 | Implement cached acoustic descriptor extraction | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-003 | 2026-11-05 | [Task](TASK-004-acoustic-descriptors.md) · [Issue #4](https://github.com/valeesGB/MUSA/issues/4) · [PR #16](https://github.com/valeesGB/MUSA/pull/16) (open) |
| TASK-005 | Validate CLAP on the external GPU and freeze encoder settings | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-003 | 2026-11-05 | [Task](TASK-005-clap-validation.md) · [Issue #5](https://github.com/valeesGB/MUSA/issues/5) · [PR #17](https://github.com/valeesGB/MUSA/pull/17) (open for review) |
| TASK-006 | Build resumable embedding extraction and exact dense retrieval | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-005 | 2026-11-05 | [Task](TASK-006-dense-retrieval.md) · [Issue #6](https://github.com/valeesGB/MUSA/issues/6) |
| TASK-007 | Implement strict catalog and acoustic filters | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-004 | 2026-11-05 | [Task](TASK-007-strict-filters.md) · [Issue #7](https://github.com/valeesGB/MUSA/issues/7) |
| TASK-008 | Implement BM25 indexing and reciprocal rank fusion | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-006, TASK-007 | 2026-11-05 | [Task](TASK-008-bm25-fusion.md) · [Issue #8](https://github.com/valeesGB/MUSA/issues/8) · [PR #21](https://github.com/valeesGB/MUSA/pull/21) (open for review) |
| TASK-009 | Expose retrieval through a reusable engine and CLI | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-008 | 2026-11-05 | [Task](TASK-009-engine-cli.md) · [Issue #9](https://github.com/valeesGB/MUSA/issues/9) · [PR #22 open](https://github.com/valeesGB/MUSA/pull/22) |
| TASK-010 | Freeze the automatic benchmark and ablation protocol | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-003 | 2026-11-05 | [Task](TASK-010-benchmark-protocol.md) · [Issue #10](https://github.com/valeesGB/MUSA/issues/10) |
| TASK-011 | Run and document proxy evaluation | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-009, TASK-010 | 2026-11-05 | [Task](TASK-011-proxy-evaluation.md) · [Issue #11](https://github.com/valeesGB/MUSA/issues/11) · [PR #23](https://github.com/valeesGB/MUSA/pull/23) (open for review) |
| TASK-012 | Extract, index, and evaluate the full FSLD library | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-011 | 2026-11-05 | [Task](TASK-012-full-library-evaluation.md) · [Issue #12](https://github.com/valeesGB/MUSA/issues/12) · [PR #24](https://github.com/valeesGB/MUSA/pull/24) (open for review) |
| TASK-013 | Publish reproducibility instructions and final retrieval report | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) | done | TASK-012 | 2026-11-05 | [Task](TASK-013-retrieval-report.md) · [Issue #13](https://github.com/valeesGB/MUSA/issues/13) · [PR #25](https://github.com/valeesGB/MUSA/pull/25) (open for review) |
| TASK-014 | Build web interface for human listening judgments | none | done | TASK-009, TASK-011, TASK-012 | 2026-11-06 | [Task](TASK-014-human-listening-interface.md) · [Issue #26](https://github.com/valeesGB/MUSA/issues/26) |
