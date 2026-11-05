# Full-library extraction and frozen evaluation

## State

Recorded observations. Automatic annotation agreement and filter compliance do
not independently validate musical correctness or perceived semantic relevance.

## Updated

2026-11-05.

## Related records

[TASK-012](../tasks/TASK-012-full-library-evaluation.md),
[TASK-011](../tasks/TASK-011-proxy-evaluation.md),
[proxy evaluation](2026-11-05-proxy-evaluation.md),
[frozen protocol](../../benchmarks/v1/protocol.md),
[scaling freeze](artifacts/proxy-evaluation-v1/scaling.json),
[engine](2026-11-05-engine-cli.md),
[reproduction guide](../design/retrieval-reproduction-v1.md).

## Question and reproducibility context

Evaluate the five frozen A/B/C/D/D-no-BM25 configurations on the full 9,486-loop
FSLD library using the exact frozen benchmark v1 protocol and scaling configuration
adopted in TASK-011. No thresholds, weights, or settings were modified or tuned.

The tested source revision integrates verified contracts, strict filtering, exact BM25,
reciprocal rank fusion, and the retrieval engine CLI. All extraction inputs match
the audited full dataset. One source WAV (`fsld:395035`, `395035.wav`) has zero
audio frames; its file SHA-256 matches the audited archive hash. Following the
contract and failure policy, the pipeline retained an explicit failure record for
this loop in descriptors and embeddings rather than altering or synthesizing data.

Inference uses single-threaded CPU execution with `OMP_NUM_THREADS=1`,
`MKL_NUM_THREADS=1`, and `OPENBLAS_NUM_THREADS=1`. Hugging Face and tokenizer
access are offline.

## Commands

Working directory `/tmp/musa-issue-12`:

```sh
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python -m pytest tests -q
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python scripts/validate_benchmark.py
/home/giacolees/Projects/musa/.venv/bin/python scripts/verify_full_artifacts.py \
  --run-root /home/giacolees/Projects/musa/data/processed/full_library_run \
  --sample-root /home/giacolees/Projects/musa/data/processed/retrieval_contracts \
  --audit-root /home/giacolees/Projects/musa/data/processed/fsld_audit

OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
PYTHONPATH=/tmp/musa-issue-12/src \
/home/giacolees/.cache/musa-clap-venv/bin/python scripts/evaluate_retrieval.py \
  --bundle /home/giacolees/Projects/musa/data/processed/full_library_run/imported/dense \
  --audio-root /home/giacolees/Projects/musa \
  --descriptor-manifest /home/giacolees/Projects/musa/data/processed/full_library_run/imported/acoustics/descriptors.manifest.json \
  --descriptor-root /home/giacolees/Projects/musa/data/processed/full_library_run/imported/acoustics \
  --descriptor-input-root /home/giacolees/Projects/musa/data/processed/full_library_run/imported/retrieval_contracts \
  --audit-root /home/giacolees/Projects/musa/data/processed/fsld_audit \
  --checkpoint /home/giacolees/Projects/musa/data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --catalog full --output-dir /tmp/musa-issue-12-full-evaluation-v1
```

## Outputs and observations

Verification: **175 tests pass**; benchmark freeze validation passes. Imported
artifact verification validates all 9,486 library rows:
- 9,486 descriptor rows with 9,485 successful values for estimated BPM, LFER,
  centroid, and RMS, and 1 explicit recorded failure (`fsld:395035`).
- 9,485 dense embeddings (shape `[9485, 512]`, float32) with 1 explicit recorded
  failure (`fsld:395035`).
- Imported configuration hashes match the frozen proxy configuration exactly.

Both impossible control queries validate as returning 0 eligible candidates across
all 9,486 library candidates.

At k=5, joint compliance evaluates the 12 requests with explicit constraints (60
requested slots); coverage evaluates all 14 requests (70 slots):

| Configuration | Returned/all slots | Joint passes/requested slots | Joint returned compliance | Empty queries | Expected-empty controls |
| --- | --- | --- | --- | --- | --- |
| A | 55/70 | 9/60 | 16.4% | 0/14 | 0/2 |
| B | 59/70 | 49/60 | 100.0% | 2/14 | 2/2 |
| C | 55/70 | 44/60 | 80.0% | 1/14 | 1/2 |
| D | 49/70 | 49/60 | 100.0% | 2/14 | 2/2 |
| D-no-BM25 | 49/70 | 49/60 | 100.0% | 2/14 | 2/2 |

Configurations B, D, and D-no-BM25 achieve 100.0% compliance on all returned results
and 2/2 accuracy on impossible controls.

Role annotation checks have four role requests (20 fixed slots):
- A has 0 eligible matches / 15 returned slots.
- B, D, and D-no-BM25 each return 19 slots with 4 eligible matches out of 4 eligible
  returned labels (100% conditional agreement, lower bound 4/20).
- C returns 20 slots with 4 eligible matches out of 4 eligible returned labels
  (100% conditional agreement, lower bound 4/20).
- Eligible single/multiple annotator counts for B/C/D/D-no-BM25 are 3 single and 1 multiple.

Pooled CPU latency on the full library (in milliseconds):

| Configuration | Warm encoding median/p95 | Warm retrieval median/p95 | Cold loading median/p95 |
| --- | --- | --- | --- |
| A | N/A | 10.420/12.275 | 1150.561/1158.431 |
| B | N/A | 1529.196/1900.957 | 1818.816/1832.710 |
| C | 133.876/135.381 | 788.817/1139.598 | 1150.477/13430.716 |
| D | 133.451/134.503 | 1722.068/2098.627 | 1817.008/14712.279 |
| D-no-BM25 | 133.668/135.924 | 1712.792/1910.572 | 1820.819/14779.214 |

The [committed bundle](artifacts/full-evaluation-v1/summary.json) contains
[outcomes.json](artifacts/full-evaluation-v1/outcomes.json),
[timings.json](artifacts/full-evaluation-v1/timings.json),
[run.json](artifacts/full-evaluation-v1/run.json),
[input-manifests.json](artifacts/full-evaluation-v1/input-manifests.json), and
[artifact-verification.json](artifacts/full-evaluation-v1/artifact-verification.json).

## Interpretation and limits

1. **Failure accounting and unconstrained text queries**:
   Because `fsld:395035` has zero audio frames and cannot produce a CLAP embedding,
   it is recorded as an explicit failure. In unconstrained text queries (where no
   metadata filter excludes `fsld:395035`), the candidate set includes all 9,486
   members while the dense index matrix contains 9,485 vectors. The strict engine
   invariant (`dense ranking must cover every eligible candidate exactly once`)
   correctly raises a `ValueError`, which the evaluator captures as a query failure
   rather than silently dropping candidates.
2. **Strict filtering and control accuracy**:
   Strict filtering configurations (B, D, D-no-BM25) achieve 100% compliance on
   returned results and successfully reject both impossible controls.
3. **Scaling behavior**:
   Dense matrix search scales from 0.68 ms (proxy) to 10.42 ms (full library) on CPU.
   Hybrid filtering over 9,486 full acoustic descriptor rows scales to ~1.7 s median
   warm latency. Cold loading with CLAP initialization requires ~13–15 s p95.
4. **Limits**:
   Annotation checks are circular with respect to the source tags. Perceived
   semantic and musical quality remain independently unvalidated.
