# Experiments and verification

## State

Dated records of commands and observations. No retrieval benchmark has been run
under RM-001; proposed metrics and comparisons live in evaluation.

## Updated

2026-11-05.

## Notes

| Note | Purpose | State |
| [BM25/fusion](2026-11-05-bm25-fusion.md) | Formula, all-eligible ranks and real proxy repeatability | Recorded verification |
| --- | --- | --- |
| [Dense retrieval](2026-11-05-dense-retrieval.md) | Real 400-loop GPU extraction, resume/cache reuse and copied CPU exact search | Recorded TASK-006 acceptance; no semantic relevance claim |
| [CLAP GPU acceptance](2026-11-05-clap-gpu-validation.md) | Two GPU runs, both-GPU readiness, portable CPU checks | Recorded acceptance; encoder settings adopted |
| [CLAP validation](2026-11-05-clap-validation.md) | Candidate environment, CPU smoke and portable checks | Recorded CPU development checks; final acceptance in GPU record |
| [Acoustic descriptors](2026-11-05-acoustic-descriptors.md) | Two complete proxy passes, cache and numerical verification | Recorded observations; no musical accuracy claim |
| [Retrieval contracts](2026-11-05-retrieval-contracts.md) | Query/result round trips, artifact rejection and local audited adapter | Recorded verification; no retrieval performance claims |
| [FSLD catalog audit](2026-11-05-fsld-catalog-audit.md) | Identity, annotations, corrections and versioned evaluation eligibility | Recorded audit; musical correctness unvalidated |
| [FSLD download and integrity](2026-11-05-fsld-download.md) | Download commands, measured counts/checksums and integrity limits | Recorded run; does not validate annotation correctness |
| [Documentation reorganization](2026-11-05-docs-reorganization.md) | Migration map, preservation review and navigation checks | Completed documentation verification; no research measurements |

## Related records

[Knowledge base](../README.md), [evaluation proposals](../evaluation/index.md),
[task registry](../tasks/index.md), [experiment template](../templates/experiment.md).

- [Strict filter verification](2026-11-05-strict-filters.md): recorded observations; 147 tests and read-only proxy constraint checks.

- [Full library](2026-11-05-full-library-evaluation.md): recorded observations; 175 tests, 9,486-loop coverage, explicit failure accounting for 0-frame loop, all five ablations and 2,450 timed retrieval samples.
- [Benchmark freeze verification](2026-11-05-benchmark-freeze.md): 28 validated
  requests, executable ablations/metric helpers and hash lock; no retrieval results.

- [Engine/CLI verification](2026-11-05-engine-cli.md): 161 tests and exact real CPU Python/CLI equality (recorded observations).
- [Frozen proxy evaluation](2026-11-05-proxy-evaluation.md): recorded observations; 175 tests, 400-loop coverage, all five ablations and 2,450 timed retrieval samples.

- [Judge protocol freeze](2026-11-06-judge-protocol.md): seven passing integrity/control-definition checks, no inference.

- [Judge contracts](2026-11-06-judge-contracts.md): 28 passing synthetic schema/capability/provenance checks; no real inference.

- [Judge pools](2026-11-06-judge-pools.md): two identical real 232-file exports; all 375 slots retained; no judge-quality results.

- [Judge execution](2026-11-06-judge-execution.md): 39 focused checks; [local](2026-11-06-local-judge-smoke.md) and [caption](2026-11-06-caption-adapter-smoke.md) development failures retained; hosted access unavailable.

- [Structured judge smoke](2026-11-06-structured-judge-smoke.md): four real schema-valid local/caption checks and 58 targeted tests; hosted acceptance pending.

- [Hosted judge smoke](2026-11-06-hosted-judge-smoke.md): user-attested disabled billing; real requests fail with 503, 503 and timeout; no hosted acceptance.

- [Alternative-model diagnostics](2026-11-06-hosted-judge-smoke.md#alternative-model-diagnostics): 2.5 models unavailable to new users; 3.5 Flash-Lite returns a schema-valid development audio judgment; diagnostic only.

- [Flamingo development](2026-11-06-flamingo-development.md): pinned Music Flamingo 2601 and Audio Flamingo 3 checks; format/input failures remain explicit, no adoption.

- [Hosted v1.2 acceptance](2026-11-06-hosted-judge-v1.2.md): two real strict hosted pointwise/pairwise judgments, unchanged resume and 63 targeted tests; no reliability claim.

- [Judge reliability pilot](2026-11-06-judge-reliability-pilot.md): completed v1.2 frozen pilot: local/caption no-go, hosted attempts resource-aware pending, empty eligible shortlist; 74 tests and offline reproducible evidence.

- [Open-weight judge follow-up](2026-11-06-open-audio-judges.md): real Qwen3/MOSS development, strict output and timeout blockers, user-requested FIGMA/NVIDIA source assessment; no new pilot admission.

- [MOSS constrained judge](2026-11-06-moss-structured-judge.md): v1.5 fixes native schema output (102/102 valid); completed unchanged-threshold pilot no-go, independently recounted.

- [Qwen3-Omni Instruct existing-task test](2026-11-06-qwen-instruct-existing-task.md): pinned v1.6 passes native development; completed 102-response existing-task pilot no-go, independently recounted before simplification.

- [Simpler relevance diagnostic](2026-11-07-simple-relevance.md): separate v2.0 single-audio label task after complete Qwen existing-task testing; 62/62 valid per model, stable labels but one failed gate each; independently recounted, natural-loop semantic validity unvalidated.

- [Default two-GPU MOSS benchmark](2026-11-07-moss-default-benchmark.md): user-selected simpler default, frozen A/B/D comparison over ten non-final queries; complete, 101 valid presentations and 10/10 cross-device consistency; MOSS favors A, exploratory semantic relevance only.

- [Standalone FIGMA retrieval](2026-11-07-figma-retrieval.md): completed 9,486-row extraction and fresh MOSS comparison, independent recount/resume verified (TASK-026).
