# Evaluation

## State

Frozen automatic protocol, reusable runner and recorded proxy evidence. RM-001's confirmed
automatic-only scope governs that first deliverable. The separate draft
[RM-002](../roadmaps/RM-002-audio-language-judges.md) plans judge evaluation and
human comparison; its implementation and protocol freeze remain unstarted.
TASK-014 supplies a listening interface, not evidence that human ratings exist.

## Updated

2026-11-09.

## Notes

| Note | Purpose | State |
| --- | --- | --- |
| [Frozen benchmark v1](../../benchmarks/v1/protocol.md) | Queries, executable ablations, metrics, latency and hash freeze | Frozen; no retrieval results |
| [Retrieval metrics](retrieval-metrics.md) | Constraint, annotation-based relevance and latency definitions; historical extensions | Proposal; semantic targets unvalidated, final aggregation TODO |
| [Ablation study](ablation-study.md) | A–D configurations, historical queries/predictions, current benchmark constraints | Planned; numerical matrix is hypothetical, broader DAW scope superseded |
| [Judge-evaluation roadmap](../roadmaps/RM-002-audio-language-judges.md) | Survey, frozen protocol, blinded top-5 pools, adapters, reliability and human/model comparison | Draft; TASK-015–TASK-022 todo; no judge selected or evaluated |

## Related records

[Knowledge base](../README.md), [RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[TASK-001](../tasks/TASK-001-catalog-audit.md), [measured evidence](../experiments/index.md).

- [Running benchmark v1](running-benchmark-v1.md): verified proxy/full invocation and output/resume semantics.
- [Proxy results](../experiments/2026-11-05-proxy-evaluation.md): measured automatic comparisons; independent relevance remains unvalidated.

- [Conditional generated-domain presence diagnostic](generated-presence-followup.md): proposed bounded follow-up after a v3 reference pass; generation resources and independent listeners remain required.

- [Generated-sound classifier validation](../tasks/TASK-037-generated-classifier-validation.md): planned after generation; compatible fields retained and no other-benchmark validation prerequisite (2026-11-09). The earlier conditional v3 diagnostic is historical for RM-003.

- Current RM-003 scope is [generated-sample labeling and validation](../roadmaps/RM-003-synthetic-audio-benchmark.md), ending in a dataset release. Retrieval comparison TASK-033 is cancelled in this scope; TASK-037 owns classifier/sample evidence and final labels (2026-11-09).
