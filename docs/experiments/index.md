# Experiments and verification

## State

Dated records of commands and observations. No retrieval benchmark has been run
under RM-001; proposed metrics and comparisons live in evaluation.

## Updated

2026-11-08.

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

- [Classifier feasibility](2026-11-07-classifier-feasibility.md): recorded independent Essentia/PANNs diagnostics and runtime; no-go for six-target screening.

## Related records

[Knowledge base](../README.md), [evaluation proposals](../evaluation/index.md),
[task registry](../tasks/index.md), [experiment template](../templates/experiment.md).

- [Strict filter verification](2026-11-05-strict-filters.md): recorded observations; 147 tests and read-only proxy constraint checks.

- [Full library](2026-11-05-full-library-evaluation.md): recorded observations; 175 tests, 9,486-loop coverage, explicit failure accounting for 0-frame loop, all five ablations and 2,450 timed retrieval samples.
- [Benchmark freeze verification](2026-11-05-benchmark-freeze.md): 28 validated
  requests, executable ablations/metric helpers and hash lock; no retrieval results.

- [Engine/CLI verification](2026-11-05-engine-cli.md): 161 tests and exact real CPU Python/CLI equality (recorded observations).
- [Frozen proxy evaluation](2026-11-05-proxy-evaluation.md): recorded observations; 175 tests, 400-loop coverage, all five ablations and 2,450 timed retrieval samples.

- [Classifier presence reassessment](2026-11-08-classifier-presence-feasibility.md): v1 preservation, audited inference, exploratory duration diagnostics and independent predeclared v2 presence assessment.

- [Precision-focused confirmation v3](2026-11-08-classifier-precision-confirmation.md): predeclared constrained thresholds, fresh 480-reference assessment, paired F1 comparators and strings access audit.

- [Role-score summation verification](2026-11-08-classifier-role-score-sums.md): 480 preserved Essentia records, exact numeric replay, above-one sums, packaged mapping and 236 passing tests.

- [FSLD aggregate-role validation](2026-11-08-fsld-role-score-validation.md): predeclared role-score assessment, native error recovery with preserved initial attempts and grouped uncertainty.
