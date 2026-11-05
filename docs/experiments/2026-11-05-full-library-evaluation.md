# Full-library extraction and evaluation

## State

Extraction in progress; full evaluation and acceptance pending verified TASK-011.
No full-library retrieval result is claimed.

## Updated

2026-11-05.

## Related records

[TASK-012](../tasks/TASK-012-full-library-evaluation.md),
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[acoustic settings](../design/acoustic-descriptors-v1.md),
[encoder settings](../design/clap-candidate-v1.md),
[contracts](../design/retrieval-contracts-v1.md).

## Question and reproducibility context

Can the adopted proxy numerical extraction and subsequently frozen benchmark be
reused on every audited full member without changing source data or settings?

Extraction began from branch `issue-12-full-library`, revision `b8d6e2b` plus
TASK-012 plan changes. Repository source is `/tmp/musa-issue-12`; authoritative
inputs and outputs are rooted at `/home/giacolees/Projects/musa` (called `$ROOT`
below). No source audio/catalog changes are authorized or needed.

One acoustic process and one CLAP process run concurrently before benchmark timing.
Both use `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1` and
`PYTHONPATH=/tmp/musa-issue-12/src`. CLAP uses frozen batch size one, cuda:0,
seed 42 and its adopted deterministic settings; acoustic extraction uses the
unchanged `configuration()` and existing reusable numerical cache. Resource-heavy
extraction must pause before TASK-011 final CPU timing. No benchmarks run concurrently.

## Commands

From `/tmp/musa-issue-12`, with `ROOT=/home/giacolees/Projects/musa` and the thread/
PYTHONPATH environment above:

```bash
$ROOT/.venv/bin/python scripts/verify_full_library.py \
  --sample-root "$ROOT/data/processed/retrieval_contracts" \
  --audit-root "$ROOT/data/processed/fsld_audit" --audio-root "$ROOT" \
  --checkpoint "$ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --output "$ROOT/data/processed/full_library_run/preflight.json"
$ROOT/.venv/bin/python scripts/extract_acoustic_descriptors.py \
  --sample-manifest "$ROOT/data/processed/retrieval_contracts/samples.manifest.json" \
  --sample-root "$ROOT/data/processed/retrieval_contracts" \
  --input-root "$ROOT/data/processed/fsld_audit" --audio-root "$ROOT" --catalog full \
  --cache-dir "$ROOT/data/processed/acoustic_cache" \
  --output-dir "$ROOT/data/processed/full_library_run/acoustics"
/home/giacolees/.cache/musa-clap-venv/bin/python scripts/extract_embeddings.py \
  --checkpoint "$ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --output-dir "$ROOT/data/processed/full_library_run/dense" --audio-root "$ROOT" \
  --audit-root "$ROOT/data/processed/fsld_audit" --catalog full --device cuda:0
```

## Outputs and observations

Ignored local artifacts: `data/processed/full_library_run/`, including separate
`acoustics/`, `dense/`, redirected process logs and `preflight.json`.
Preflight passed: 9,486 unique IDs, 9,479 unique audio hashes, seven duplicate-byte
groups, 11,022,096,148 audio bytes and zero hash failures. Checkpoint matches encoder
v1. Ordered ID/hash/path/size fingerprint:
`2759485dbc92de3249bef71ce1183df7825b8855593168d4d46c62759f44969d`.
Sample manifest SHA-256: `a2bb99a7e15fbd1980522fbdedd1161a978c5c24b6fdacfcfdbde12739c361b6`.
Preflight environment: Python 3.12.14, NumPy 2.5.4, pandas 3.1.1, pyarrow 26.0.1,
pydantic 2.14.3; Linux 7.2.5-3-omarchy x86_64, glibc 2.44.

TODO: record measured completion, alignment, hash preservation, imported artifact
validity, resume/cache results, full environment and frozen evaluation outputs.

Extraction coordination: both extraction processes were suspended with SIGSTOP
after approximately four minutes, at TASK-011 timing request. Completed cache
entries remain reusable; resuming the same processes does not change numerical
settings. Both resumed with SIGCONT after TASK-011 released timing resources; approximately
27 minutes of suspension affects extraction wall-clock time only. Parent accepted
proxy prerequisite evidence; final full evaluation waits integration of its final
recorded revision.

## Interpretation and limits

Final indexing and evaluation wait for TASK-011 acceptance and verified engine/
benchmark commits. Existing acoustic/CLAP settings permit extraction prefill but
supply no evidence about relevance. All annotation checks retain audit eligibility
limits; stylistic relevance and musical ground truth remain independently unvalidated.
