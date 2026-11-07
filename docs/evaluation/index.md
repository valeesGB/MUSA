# Evaluation

## State

Frozen automatic protocol, reusable runner and recorded proxy evidence. RM-001's confirmed
automatic-only scope governs that first deliverable. The separate active
[RM-002](../roadmaps/RM-002-audio-language-judges.md) has frozen judge protocols,
implemented adapters and recorded pilots/diagnostics. No judge is adopted; final
inference and human agreement remain gated.
TASK-014 supplies a listening interface, not evidence that human ratings exist.

## Updated

2026-11-06.

## Notes

| Note | Purpose | State |
| --- | --- | --- |
| [Frozen benchmark v1](../../benchmarks/v1/protocol.md) | Queries, executable ablations, metrics, latency and hash freeze | Frozen; no retrieval results |
| [Retrieval metrics](retrieval-metrics.md) | Constraint, annotation-based relevance and latency definitions; historical extensions | Proposal; semantic targets unvalidated, final aggregation TODO |
| [Ablation study](ablation-study.md) | A–D configurations, historical queries/predictions, current benchmark constraints | Planned; numerical matrix is hypothetical, broader DAW scope superseded |
| [Judge-evaluation roadmap](../roadmaps/RM-002-audio-language-judges.md) | Survey, frozen protocol, blinded top-5 pools, adapters, reliability and human/model comparison | Active; implementations and pilots recorded, no adopted judge; final study gated |
| [Judge survey v1](judge-survey-v1.md) | Three-family comparison and justified pilot shortlist | Source-verified recommendation; runtime unmeasured |

| [Judge protocol v1](judge-protocol-v1.md) | Frozen rubrics, split quarantine, controls, thresholds and analysis | Frozen before inference, 2026-11-06 |

## Related records

[Knowledge base](../README.md), [RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[TASK-001](../tasks/TASK-001-catalog-audit.md), [measured evidence](../experiments/index.md).

- [Running benchmark v1](running-benchmark-v1.md): verified proxy/full invocation and output/resume semantics.
- [Proxy results](../experiments/2026-11-05-proxy-evaluation.md): measured automatic comparisons; independent relevance remains unvalidated.

- [Judge pools v1](judge-pools-v1.md): reproducible blinded top-five inputs, private rank map and user-excluded human session; preparation verified.

- [Judge protocol v1.1](judge-protocol-v1.1.md): frozen development decoding amendment; v1 preserved, fresh pilot required.

- [Hosted judge alternatives](hosted-judge-alternatives.md): proposed free/paid non-Google candidates with verified source pricing; no adoption or paid calls.

- [Self-hosted judge test matrix](judge-survey-v1.md#self-hosted-test-matrix-extension--2026-11-06): five user-requested candidates, pending local resource, format and reliability checks; frozen study unchanged.

- [Judge protocol v1.2](judge-protocol-v1.2.md): explicit 3.5 Flash-Lite hosted replacement and optional Flamingo exclusions; frozen development amendment, fresh pilot required.

- [Open-weight judge candidates v2](judge-open-candidates-v2.md): pinned Qwen3/MOSS/Step audit, user-requested FIGMA and original NVIDIA runtime assessment; development only, no adoption.

- [Judge protocol v1.3](judge-protocol-v1.3.md): frozen local Qwen3-Omni native-reasoning development override; prior prompts, control counts and thresholds unchanged, fresh pilot required.

- [Judge protocol v1.4](judge-protocol-v1.4.md): pinned official MOSS-Music native code and runtime; development format failures recorded, no pilot admission.

- [Judge protocol v1.5](judge-protocol-v1.5.md): user-authorized MOSS generation-time format remediation; unchanged musical rubric and full pilot gates.

- [Judge protocol v1.6](judge-protocol-v1.6.md): pinned Qwen3-Omni Instruct existing-task test, before separately simplifying the contract.

- [Simpler relevance v2.0](simple-relevance-v2.md): separate single-audio categorical development diagnostics, crossed mechanistic controls and explicit unvalidated natural-loop semantics; never a final go.

- [Default MOSS benchmark v2.1](default-moss-benchmark-v2.1.md): user-selected simpler default, explicit two-replica placement and frozen exploratory A/B/D preference on ten non-final queries.

- [Standalone FIGMA retrieval v1](figma-retrieval-v1.md): frozen non-final full-library comparison protocol (TASK-026).
