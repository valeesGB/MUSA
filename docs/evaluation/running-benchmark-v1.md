# Running frozen benchmark v1

## State

Implemented; verified on the proxy. Full-library execution is TASK-012.

## Updated

2026-11-05.

## Related records

[Protocol](../../benchmarks/v1/protocol.md),
[proxy evidence](../experiments/2026-11-05-proxy-evaluation.md),
[scaling freeze](../experiments/artifacts/proxy-evaluation-v1/scaling.json),
[TASK-011](../tasks/TASK-011-proxy-evaluation.md),
[TASK-012](../tasks/TASK-012-full-library-evaluation.md).

Use the frozen CLAP environment from `requirements/clap.lock`, with the checkpoint
and tokenizer already cached locally. The script forces offline Hugging Face
access. From a clean source checkout, validate the benchmark first:

```sh
python scripts/validate_benchmark.py
OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=src \
  python scripts/evaluate_retrieval.py \
  --bundle /path/to/library-embedding-bundle \
  --audio-root /path/to/repository-with-data \
  --descriptor-manifest /path/to/descriptors/descriptors.manifest.json \
  --descriptor-root /path/to/descriptors \
  --descriptor-input-root /path/to/descriptor-source-samples \
  --audit-root /path/to/fsld_audit \
  --checkpoint /path/to/music_audioset_epoch_15_esc_90.14.pt \
  --catalog full --output-dir /path/to/new-full-report
```

Use `--catalog proxy` and the corresponding proxy artifacts for proxy repetition.
The audio root resolves membership-relative audio paths. Descriptor input root
resolves the input references in the descriptor manifest; descriptor root resolves
its output reference. The audit root supplies conservative per-field annotation
counts using source sound IDs and the selected catalog membership.

The command executes all five configurations and all fourteen evaluation queries;
there are no reduced repetition or substitute-encoder switches. It first runs one
warm process sharing the loaded model/library across all query/configurations,
then five fresh cold workers per query/configuration. Run no other benchmark or
resource-heavy extraction simultaneously. Each measured stage has a 120-second
deadline; cold interpreter/module/thread setup precedes measured initialization.

Outputs are `run.json` (revision/environment/inputs), `outcomes.json` (one quality
record per query/configuration, original and projected queries, engine Response
or internal raw IDs, requested-field metrics), `timings.json` (all raw stage
times/failures), and `summary.json` (k=1/3/5, strata, annotation eligibility,
controls, coverage and latency). No semantic relevance judgment is inferred.
Per-worker atomic checkpoints/logs remain in `raw/`. Repeat the identical command
to resume; changed source/input identity is rejected. Changed hardware, packages,
or environment require a fresh output directory even if resume validation does
not detect the change. A partial warm process is rerun as a whole to preserve
shared-model semantics. Never combine timing reports from different environments.

The [frozen scaling settings](../experiments/artifacts/proxy-evaluation-v1/scaling.json)
retain D as the established production configuration and all five ablations,
unchanged benchmark/encoder/descriptor/BM25/RRF/timeout/thread/repetition settings.
Full input identities and coverage are recorded afresh; do not tune on evaluation
outcomes or silently replace missing/failed artifacts or impossible controls.
