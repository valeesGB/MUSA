# Frozen automatic proxy retrieval evaluation

## State

Recorded observations. Automatic annotation agreement and filter compliance do
not independently validate musical correctness or perceived semantic relevance.

## Updated

2026-11-05.

## Related records

[TASK-011](../tasks/TASK-011-proxy-evaluation.md),
[frozen protocol](../../benchmarks/v1/protocol.md),
[benchmark freeze](2026-11-05-benchmark-freeze.md),
[engine](2026-11-05-engine-cli.md),
[full-library task](../tasks/TASK-012-full-library-evaluation.md).

## Question and reproducibility context

Compare the five frozen A/B/C/D/D-no-BM25 configurations on the same 400-loop
proxy, without selecting settings from evaluation outcomes. The fourteen frozen
evaluation queries are diagnostic probes, not a representative demand sample.
Development requests were used only in implementation tests, not tuned here.

The tested source revision is `09b0deb` (clean tracked worktree), integrating
verified engine `1133d62`, fusion `b8d6e2b` and benchmark `1ab286d`.
The benchmark SHA-256 is
`141431651e1ec983daa6b04e51416ca5a803b5bfbbd335fcbb490c158d4f6bf5`.
`run.json` records actual manifest/checkpoint/eligibility hashes, packages,
OS/kernel, CPU/core inventory, RAM, storage, GPU inventory, and torch/BLAS thread
settings. Inference uses CPU, one worker and one OMP/MKL/OPENBLAS/torch thread;
Hugging Face/tokenizer access is offline. Full-library extraction was suspended
throughout timing, and no concurrent benchmark jobs were run.

## Commands

Working directory `/tmp/musa-issue-11`:

```sh
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python -m pytest tests -q
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python scripts/validate_benchmark.py
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
PYTHONPATH=/tmp/musa-issue-11/src \
/home/giacolees/.cache/musa-clap-venv/bin/python scripts/evaluate_retrieval.py \
  --bundle /tmp/musa-issue-6-proxy-v1 \
  --audio-root /home/giacolees/Projects/musa \
  --descriptor-manifest /home/giacolees/Projects/musa/data/processed/acoustic_descriptors/proxy-run-1/descriptors.manifest.json \
  --descriptor-root /home/giacolees/Projects/musa/data/processed/acoustic_descriptors/proxy-run-1 \
  --descriptor-input-root /home/giacolees/Projects/musa/data/processed/retrieval_contracts \
  --audit-root /home/giacolees/Projects/musa/data/processed/fsld_audit \
  --checkpoint /home/giacolees/Projects/musa/data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --catalog proxy --output-dir /tmp/musa-issue-11-proxy-evaluation-v1
```

Large audio/model/cache artifacts remain outside Git. The same command resumes
completed cold workers using atomic raw JSON checkpoints; use a fresh output
directory after any environment/package/hardware change. Resume validation
checks benchmark, artifact hashes, catalog, source revision and tracked diff;
it does not independently reject every environment change. The recorded run
used the same environment throughout.

## Outputs and observations

Verification: **175 tests pass** (one expected short-signal librosa warning);
benchmark freeze validation passes. All 400 embeddings and all 400 descriptor
rows validate, with zero embedding failures and 100% success for estimated BPM,
LFER, centroid and RMS. The audit reports zero proxy byte-duplicate groups;
its eligible library-field counts are 343 role, 366 BPM and 227 key. These counts
are not independent musical validation.

All 70 query/configuration quality outcomes have identical repeated result IDs,
zero failures and 2,450 successful timed retrieval samples (350 cold, 2,100 warm).
Encoding has 60 cold and 360 warm samples; no-text/B encoding remains null.
Both impossible controls validate on the full 400-candidate universe.

At k=5, joint compliance uses the 12 requests with explicit constraints (60
requested slots); coverage uses all 14 requests (70 slots). Empty counts include
the two impossible controls. Strict B/D/D-no-BM25 also abstain from one ordinary
combined request; the key request for F# returns two results rather than padding.

| Configuration | Returned/all slots | Joint passes/requested slots | Joint returned compliance | Empty queries | Expected-empty controls |
| --- | --- | --- | --- | --- | --- |
| A | 70/70 | 13/60 | 21.7% | 0/14 | 0/2 |
| B | 52/70 | 42/60 | 100.0% | 3/14 | 2/2 |
| C | 58/70 | 36/60 | 75.0% | 1/14 | 1/2 |
| D | 52/70 | 42/60 | 100.0% | 3/14 | 2/2 |
| D-no-BM25 | 52/70 | 42/60 | 100.0% | 3/14 | 2/2 |

Role annotation checks have four role requests and 20 fixed slots: A has 6
eligible matches/20 eligible returned labels (lower bound 6/20, conditional 6/20);
B/C/D/D-no-BM25 each have 15 eligible matches/15 eligible labels (lower bound
15/20, conditional 15/15). Eligible single/multiple-annotator returned-slot counts
are A 16/4, B 12/3, C 13/2, D 12/3 and D-no-BM25 12/3. Per-field BPM/key checks,
nulls, k=1/3/5 denominators, category macro means, missing/failed-value counts,
ordinary/control strata and per-query metrics are retained in machine reports.
The labels also constrain retrieval, so these are agreement checks.

CPU latency below is pooled over the frozen requests, in milliseconds. Each
warm retrieval distribution has n=420; applicable encoding n=90 per configuration
(B n=0). Cold loading n=70 includes text-free and text model-loading requests;
its p95 exposes their substantial difference. Per-query/stage raw samples and
cold/warm median/p95 are preserved in the reports.

| Configuration | Warm encoding median/p95 | Warm retrieval median/p95 | Cold loading median/p95 |
| --- | --- | --- | --- |
| A | 135.408/141.000 | 0.681/52.050 | 131.942/11298.087 |
| B | N/A | 30.270/255.456 | 152.374/155.347 |
| C | 134.692/136.358 | 17.305/237.045 | 132.170/11314.117 |
| D | 133.810/135.675 | 31.259/257.302 | 153.207/11341.071 |
| D-no-BM25 | 133.654/135.475 | 30.651/254.413 | 153.633/11350.991 |

The [committed bundle](artifacts/proxy-evaluation-v1/summary.json) contains
[original/execution queries, responses and per-query metrics](artifacts/proxy-evaluation-v1/outcomes.json),
[all raw timing samples and failures](artifacts/proxy-evaluation-v1/timings.json),
[revision/environment/input fingerprints](artifacts/proxy-evaluation-v1/run.json),
[validated input manifests](artifacts/proxy-evaluation-v1/input-manifests.json),
and the [full-scaling freeze](artifacts/proxy-evaluation-v1/scaling.json).
JSON is compacted without dropping content. Uncompacted raw workers/logs remain
at `/tmp/musa-issue-11-proxy-evaluation-v1`; checkpoint/model/audio binaries are
not committed. [The reusable invocation](../evaluation/running-benchmark-v1.md)
changes only library-specific input paths/catalog/output for full scaling.


## Interpretation and limits

All metrics use the original query, even for fields ignored by a baseline.
A removes constraints; B ignores semantic text and orders eligible IDs; C uses
only role/annotated BPM/corrected key, without descriptors; D combines all filters
and RRF; D-no-BM25 uses the same filters with dense scores. Empty A/C projections
are internal canonical-ID baselines and never invalid production Queries.

Both impossible controls are checked against every library candidate using the
full constraint policy before expected-empty accuracy is computed. Correct
abstention lowers pooled result coverage; ordinary/control strata expose this.
Annotation metrics use conservative field-specific eligibility; unknown labels
are excluded from conditional agreement and remain absent fixed-denominator
slots. Returned eligible single/multiple-annotator counts are separate.
These labels also inform filtering, so agreement is descriptive and circular
with respect to the sources. Semantic relevance and independent validity are null.

Cold means five fresh child processes per query/configuration. Interpreter
startup, module imports and torch thread setup precede the measured loading
stage. Loading includes library/model loading and compatibility-prompt encoder
verification; encoding times the first query-specific tokenization/forward/
normalization. Compatibility verification already performs model forwards.
OS file cache is uncontrolled and often warm. Reported total is the sum of
measured load/encoding/retrieval stages for each sample, not process launch wall
time; total medians are computed from individual totals, never stage medians.
Warm runs use one process/library/model across all configurations and stable
query-ID order, five untimed warmups per query/config and thirty timed repeats.
No query-vector memoization or result cache is used. A/C and B/D engine views
share the same loaded encoder while enforcing distinct descriptor policies.
The 120-second deadline applies separately to measured loading/encoding/retrieval.

No thresholds, checkpoint, filtering policy, BM25 settings, RRF constant,
query text, query counts, or metric definitions were selected from the results.
The same frozen configuration and runner are intended for TASK-012 full scaling;
full-library counts/hashes will change and must be recorded separately.
