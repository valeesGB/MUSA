# Dense retrieval v1

## State

Implemented frozen CLAP extraction and exact in-memory search for TASK-006.

## Updated

2026-11-05.

## Related records

[TASK-006](../tasks/TASK-006-dense-retrieval.md), [encoder](clap-candidate-v1.md),
[contracts](retrieval-contracts-v1.md), [evidence](../experiments/2026-11-05-dense-retrieval.md).

`musa.retrieval.dense.extract_embeddings` accepts authoritative samples, output
and audio roots, and a frozen encoder. One process writes each output directory.
An atomic resume identity binds complete ordered sample records, catalog, frozen
configuration and tokenizer fingerprint; changing these requires a fresh directory.
Cache keys bind audio SHA-256, configuration and tokenizer. Each numerical entry
has a SHA-256 receipt; incomplete writes without receipts are recomputed, while
corrupt committed entries fail explicitly. Source bytes are hashed and decoded on
every pass, including cache hits. Failures are recorded and retried on the next run.
`max_new` permits bounded work before final export; KeyboardInterrupt preserves
previous complete cache entries. Successful rows retain authoritative input order.

Portable output contains samples and embedding v1 manifests, Parquet samples,
float32 `audio.npy`, resume provenance and fingerprinted `encoder.json` with
reference prompt vectors. Transfer the complete directory (cache is unnecessary
for retrieval). `load_embeddings` checks input/output hashes, frozen settings,
identity, failure accounting, dimensions, finite values and unit norms.
`verify_query_encoder` checks tokenizer identity and actual reference text vectors
against CPU/GPU tolerance from encoder v1; call it before using a fresh encoder.

`DenseIndex(root,audio_root,catalog='proxy').search(vector,top_k=5,candidate_ids=None)`
returns `DenseHit(sample_id,audio_path,score)` records. Query vectors must be unit
512-dimensional finite vectors. Compute every eligible row's dot product using
float64 accumulation over stored normalized float32 vectors, sort descending by
score then canonical ID, and resolve returned relative paths under the caller's
audio root. Unknown candidates and missing returned files fail explicitly.
An empty subset returns no hits. Failed extraction rows are absent from ranking;
consumers can inspect `index.manifest.failures`. Filtering and query/response
assembly belong to subsequent tasks. No semantic quality is established here.

```sh
python scripts/extract_embeddings.py --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output-dir data/processed/dense_proxy --device cuda:0
# Repeat the same command to resume. Check the copied bundle on CPU:
python scripts/extract_embeddings.py --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output-dir data/processed/dense_proxy --verify-cpu
```

Use the isolated environment pinned by `requirements/clap.lock`; audio-root defaults
to the repository, audit-root to `data/processed/fsld_audit`. Numerical bundles,
source audio and model weights remain outside version control.
