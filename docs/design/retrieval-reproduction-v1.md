# Retrieval v1 reproduction and completion assessment

## State

Recorded observations and verified reproduction workflow. All RM-001 roadmap milestones
(M1–M5) and completion criteria are assessed against empirical evidence. Automatic
annotation agreement and filter compliance do not independently validate musical
correctness or perceived semantic relevance.

## Updated

2026-11-05.

## Related records

[Design index](index.md), [TASK-013](../tasks/TASK-013-retrieval-report.md),
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[benchmark protocol](../../benchmarks/v1/protocol.md),
[proxy evaluation task](../tasks/TASK-011-proxy-evaluation.md),
[full evaluation task](../tasks/TASK-012-full-library-evaluation.md).
Experiment records own actual commands, measured results and artifact fingerprints;
this note owns the end-to-end procedure and completion assessment.

## Environment and untimed preparation

Run from a checkout of the reviewed revision and retain `git rev-parse HEAD` and
`git status --short`. Python 3.12 matches the recorded environments. Install the
CPU acoustic and CLAP dependencies separately, before measuring latency:

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e '.[dev,audio]'
uv venv --python 3.12 .venv-clap
uv pip sync --python .venv-clap/bin/python requirements/clap.lock
uv pip install --python .venv-clap/bin/python --no-deps -e .
export PYTHONPATH="$PWD/src"
export CPU_PYTHON="$PWD/.venv/bin/python"
export CLAP_PYTHON="$PWD/.venv-clap/bin/python"
export MUSA_ROOT=/path/to/checkout-containing-data
export RUN=/path/to/new-derived-output-directory
export AUDIT="$MUSA_ROOT/data/processed/fsld_audit"
export CHECKPOINT="$MUSA_ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt"
mkdir -p "$RUN"
```

`MUSA_ROOT` resolves catalog audio paths; `RUN` must be separate from source
catalogs/audio/audit inputs. Existing recorded data live under
`/home/giacolees/Projects/musa/data`; do not overwrite them while reproducing.
The recorded isolated CLAP interpreter is
`/home/giacolees/.cache/musa-clap-venv/bin/python`. Source audio, weights and large
numerical outputs are not committed. Obtain/build the audited inputs using the
[dataset instructions](../datasets/fsld.md) and
[audit record](../experiments/2026-11-05-fsld-catalog-audit.md), preserving provenance.

Prepare the pinned checkpoint and Hugging Face tokenizer/configuration cache
while network access is available. The [encoder protocol](clap-candidate-v1.md)
and [GPU validation record](../experiments/2026-11-05-clap-gpu-validation.md)
own checkpoint revision/hash, tokenizer identity, preprocessing and tolerance.
Use the README's pinned checkpoint download and validation command, with paths
above and a separate output directory. First model construction may download
configuration/tokenizer files. Only after successful preparation enable offline
mode for reproduction; the evaluator enforces it itself:

```sh
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
"$CPU_PYTHON" scripts/validate_benchmark.py --benchmark benchmarks/v1
```

Do not include installation/downloads, cache preparation or GPU extraction in
query latency. Retain the frozen [benchmark manifest](../../benchmarks/v1/freeze.json)
and `requirements/clap.lock`; do not regenerate the freeze to make a run pass.
Acoustic configuration incorporates source/package fingerprints, so changing the
extractor environment changes the hash and requires fresh evidence.

## Audited samples and CPU acoustic extraction

Create a portable sample artifact once; this validates all catalog audio copies
against their authoritative hashes and is not a lightweight query operation:

```sh
"$CPU_PYTHON" scripts/validate_retrieval_contracts.py \
  --audit-root "$AUDIT" --audio-root "$MUSA_ROOT" \
  --output-dir "$RUN/samples"
for CATALOG in proxy full; do
  "$CPU_PYTHON" scripts/extract_acoustic_descriptors.py \
    --sample-manifest "$RUN/samples/samples.manifest.json" \
    --sample-root "$RUN/samples" --input-root "$AUDIT" \
    --audio-root "$MUSA_ROOT" --catalog "$CATALOG" \
    --cache-dir "$RUN/acoustic-cache" --output-dir "$RUN/acoustic-$CATALOG"
done
```

Run sequentially, with one writer per output/cache directory. Repeat identical
commands to reuse verified entries/retry failed fields. The
[acoustic specification](acoustic-descriptors-v1.md) owns units, undefined fields,
source preservation, field failures and cache invalidation. Retain the samples
artifact alongside descriptors: descriptor input references resolve against it.

## Resumable GPU embeddings and portable import

On a CUDA machine with unchanged audit/audio inputs and prepared CLAP environment:

```sh
for CATALOG in proxy full; do
  "$CLAP_PYTHON" scripts/extract_embeddings.py \
    --checkpoint "$CHECKPOINT" --audit-root "$AUDIT" \
    --audio-root "$MUSA_ROOT" --catalog "$CATALOG" \
    --device cuda:0 --output-dir "$RUN/dense-$CATALOG"
done
```

Repeat the exact command to resume. `--max-new 7` permits a controlled interrupted
run before repeating without it. Keep a single writer and a stable ordered sample,
configuration and tokenizer identity. A completed command can still record
explicit failures; inspect manifests instead of assuming complete coverage.
[Dense v1](dense-retrieval-v1.md) owns the manifest/cache contract. The frozen
CLAP configuration SHA-256 is
`5518d8402fca17d85ff9b22e15cbc0022b91cc6b03c0a6be76643236d0def74d`.

Transfer each complete bundle to the query machine, including `resume.json`,
`samples.parquet`, both manifests, `encoder.json` and `audio.npy`. Cache is needed
only for resuming extraction. For example, create a relative-path checksum list
at the sender (repeat with `CATALOG=full`), copy the directory/list via your
transport, and verify at the receiver:

```sh
CATALOG=proxy
(cd "$RUN/dense-$CATALOG" && sha256sum resume.json samples.parquet \
  samples.manifest.json encoder.json audio.npy audio.manifest.json > SHA256SUMS)
# After copying to a new receiving directory:
export BUNDLE=/path/to/received-dense-proxy
(cd "$BUNDLE" && sha256sum -c SHA256SUMS)
"$CLAP_PYTHON" - "$BUNDLE" <<'PY'
from pathlib import Path
import sys
from musa.retrieval.dense import load_embeddings
samples, manifest, matrix, metadata = load_embeddings(Path(sys.argv[1]))
print({'samples': len(samples), 'shape': matrix.shape,
       'failures': len(manifest.failures), 'configuration': manifest.configuration_sha256})
PY
"$CLAP_PYTHON" scripts/extract_embeddings.py --checkpoint "$CHECKPOINT" \
  --output-dir "$BUNDLE" --verify-cpu
```

Transport checksum equality establishes bytes, not annotation or semantic
quality. Import also validates manifest hashes, sample/vector alignment,
configuration/tokenizer identities, finite unit vectors and failure accounting;
CPU verification checks actual reference query vectors within the adopted
numerical tolerance. Preserve the receiving audio root separately; audio is not
embedded in the portable bundle.

## Exact indexing and querying

There is no approximate-index build command. `RetrievalEngine` loads the exact
normalized matrix and constructs catalog BM25 over `text_tags`; eligible ranks
are fused by equal-weight RRF60. See [engine API](engine-cli-v1.md),
[dense search](dense-retrieval-v1.md), [lexical policy](lexical-fusion-v1.md) and
[strict filter contract](retrieval-contracts-v1.md).

```sh
CATALOG=proxy
printf '%s\n' '{"text":"warm analog bass loop","role":"bass","bpm":{"target":120,"tolerance":0.04}}' > "$RUN/query.json"
"$CLAP_PYTHON" scripts/retrieve.py --bundle "$BUNDLE" --catalog "$CATALOG" \
  --audio-root "$MUSA_ROOT" --checkpoint "$CHECKPOINT" --query "$RUN/query.json" \
  --descriptor-manifest "$RUN/acoustic-$CATALOG/descriptors.manifest.json" \
  --descriptor-root "$RUN/acoustic-$CATALOG" --descriptor-input-root "$RUN/samples"
```

Use README's Python example to reuse one engine/encoder; call `verify_encoder()`
before querying a new encoder. `--query -` accepts stdin; `--dense-only` disables
BM25 while retaining strict constraints. Relative paths resolve under the supplied
audio root. Missing requested values exclude candidates; impossible constraints
return fewer/zero results with diagnostics, without automatic relaxation.

## Frozen evaluation at both scales

Run only one timed benchmark at a time, after extraction/preparation stops.
Use the same frozen files, checkpoint, configuration and code for both sizes:

```sh
for CATALOG in proxy full; do
  "$CLAP_PYTHON" scripts/evaluate_retrieval.py --catalog "$CATALOG" \
    --bundle "$RUN/dense-$CATALOG" --audio-root "$MUSA_ROOT" --audit-root "$AUDIT" \
    --descriptor-manifest "$RUN/acoustic-$CATALOG/descriptors.manifest.json" \
    --descriptor-root "$RUN/acoustic-$CATALOG" --descriptor-input-root "$RUN/samples" \
    --checkpoint "$CHECKPOINT" --benchmark benchmarks/v1 \
    --output-dir "$RUN/evaluation-$CATALOG"
done
```

The evaluator verifies the freeze before scoring all 14 evaluation requests for
A/B/C/D/D-no-BM25. It uses five fresh process-cold children per request/configuration
and one loaded warm process with five excluded warmups and 30 measurements per
request/configuration. Initialization, encoding, retrieval and total latency are
separate; warm loading is null. Thread controls, package/source/config/input
hashes, hardware and actual outputs belong to the generated run provenance.
Cold totals describe measured load + encoding + retrieval after worker Python/
module setup; they are not subprocess launch wall time. OS file-cache state is
uncontrolled, including prior warm access. Keep the machine, installed packages,
thread settings and environment unchanged when resuming a timed directory:
resume identity checks frozen inputs and source state but does not reject all
environment changes. Use a fresh output directory after an environment change.
Record failures and incomplete output explicitly. Retain `summary.json`,
`outcomes.json`, `timings.json`, provenance and worker results; do not treat a
partially completed directory as an accepted benchmark. The
[protocol](../../benchmarks/v1/protocol.md) defines denominators, timeout accounting,
coverage-qualified annotation checks and timing interpretation.

## Completion assessment and report

| RM-001 criterion | Evidence or remaining gap |
| --- | --- |
| M1: reproducible provenance/eligibility audit and query/result contracts | [Audit](../experiments/2026-11-05-fsld-catalog-audit.md), [contracts](../experiments/2026-11-05-retrieval-contracts.md); met. |
| M2: proxy features or recorded failures; valid cache reuse | [Descriptor run](../experiments/2026-11-05-acoustic-descriptors.md); met. |
| M3: reproducible English dense query with valid paths/scores | [Encoder acceptance](../experiments/2026-11-05-clap-gpu-validation.md), [dense run](../experiments/2026-11-05-dense-retrieval.md); met. |
| M4: strict structured Python/CLI retrieval | [Filter checks](../experiments/2026-11-05-strict-filters.md), [BM25/fusion](../experiments/2026-11-05-bm25-fusion.md), [Python/CLI equality](../experiments/2026-11-05-engine-cli.md); met. |
| M5: versioned proxy/full compliance, annotation, coverage, failures and latency reports | [Proxy evaluation](../experiments/2026-11-05-proxy-evaluation.md), [full-library evaluation](../experiments/2026-11-05-full-library-evaluation.md); met. |
| Overall: reproducible indexing, hybrid retrieval and automatic report at both scales | Verified end-to-end at both 400 proxy and 9,486 full library scales. All M1–M5 exit criteria met. |

Constraint compliance checks implementation against requested fields. Conservative
annotation agreement measures agreement only within audited, eligible source
annotations and its denominators/coverage; it does not independently validate the
music. The [catalog audit](../experiments/2026-11-05-fsld-catalog-audit.md) owns
single-annotation counts, ambiguity and role differences, duplicates, separate key
formatting corrections, and the unresolved 9,455 published versus 9,486 distributed
count. File/hash integrity, CPU/GPU agreement and successful import are different
claims from musical relevance. Semantic Recall@k, stylistic NDCG and perceived
relevance remain unvalidated without independent judgments. Synthetic tests and
14-request diagnostic sets do not establish generalization to user workflows.

## Open questions

- Independent relevance judgments and broader user studies are outside RM-001.
