# CLAP encoder settings v1

## State

Adopted encoder settings for TASK-006 after [measured GPU/CPU acceptance](../experiments/2026-11-05-clap-gpu-validation.md).
Full-proxy extraction, ranking and retrieval remain TASK-006. The serialized
`clap-candidate-1` configuration tag is retained for artifact compatibility.

## Updated

2026-11-05.

## Related records

[TASK-005](../tasks/TASK-005-clap-validation.md), [source summary](../literature/laion-clap.md),
[GPU experiment](../experiments/2026-11-05-clap-gpu-validation.md),
[portable contracts](retrieval-contracts-v1.md).

## Checkpoint and rationale

Use the officially recommended music checkpoint
`music_audioset_epoch_15_esc_90.14.pt`, `HTSAT-base`, fusion disabled.
This recommendation motivates testing on music loops; it supplies no MUSA
semantic-quality or retrieval evidence. Checkpoint repository `lukewys/laion_clap`
revision `b3708341862f581175dba5c356a4ebf74a9b6651`, SHA-256
`fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd`.
Implementation revision `1fd4c37df5ffbfcfbad5415c170bc66cf94c9994` from LAION-AI/CLAP.
Tokenizer and RoBERTa configuration: `FacebookAI/roberta-base` revision
`e2da8e2f811d1448a5b465c236feacd80ffbac7b`, slow `RobertaTokenizer`.

[`settings()`](../../src/musa/retrieval/clap.py) is the executable specification.
The optional `clap` extra leaves existing installations free of model dependencies.
[`requirements/clap.lock`](../../requirements/clap.lock) pins the Python 3.12
validation environment; the experiment records actual installed versions.
Construction verifies package versions, source revision and checkpoint bytes.
A scoped factory override initializes RoBERTa from pinned configuration, avoiding
upstream's mutable default pretrained weights. Strict CLAP checkpoint loading then
fills all learned parameters. Construction must run sequentially.

## Audio and text settings

Decode and verify the same audio-byte snapshot using soundfile float32, reject
empty/nonfinite audio, average channels in float32, resample to 48 kHz with
librosa 0.11.0 `soxr_hq` (`fix=True`, `scale=False`). Clip to [-1,1], multiply by
32767, truncate to int16, divide by 32767 into float32, following the official
quantization convention. No loudness normalization.

Produce exactly 480,000 samples before encoding. For short inputs, repeat
`floor(480000 / length)` complete copies and zero-pad the remainder on the right.
For long inputs, take a center crop starting at `floor((length-480000)/2)`.
Exact-length inputs retain all samples. This makes the non-fusion input
reproducible and bypasses upstream random cropping. Center cropping loses context;
no experiment here compares cropping or fusion quality.

Encode text unchanged, with special tokens, max-length padding and truncation at
77 tokens. Fixed English prompts are `A bass loop.`, `A drum loop.`,
`A keyboard loop.`, `A lead melody loop.`. These exercise encoding, not relevance.
Each audio/text input is encoded separately, with batch size 1. Use float32,
evaluation and inference mode, seed 42 for Python/NumPy/torch, deterministic torch
algorithms, one CPU thread, TF32 disabled and cuDNN benchmarking disabled.
Normalize each output row using L2; require 512 dimensions, finite values,
nonzero vectors and unit norms within absolute `1e-5` (relative tolerance zero).

## Selection, artifacts and compatibility

Select the lowest canonical ID in each proxy role × duration bucket (<10 s,
≥10 s), require all eight strata and at least one input longer than 10 s.
Decode/hash all proxy candidates to derive buckets, then retain selected rows in
the authoritative sample input order. Record canonical IDs, original audio hashes,
paths, source rates/frame counts and selection policy. Preserve catalog labels;
selection does not establish musical validity.

Export v1 sample and embedding manifests, a Parquet sample envelope, `audio.npy`,
`selection.json`, and versioned `validation.json`. The report contains exact
configuration/hash, code revision/dirty state, installed environment, tokenizer
vocabulary/merges/special-token/config fingerprint, model configuration, fixed
prompts and text vectors, repeatability and CPU compatibility checks. File hashes,
manifest alignment and configuration must validate on reload. Artifacts live under
ignored `data/processed/`; experiment evidence names their locations.

Each smoke command performs audio/text inference twice and constructs a fresh
CPU model for the same prompts. Compare vectors with `atol=1e-4, rtol=1e-4`.
CPU-only exports explicitly say `pending_gpu`. GPU runs first require successful
`nvidia-smi` enumeration of both RTX A6000 GPUs and allocation/computation on each;
only one GPU runs inference. Run two separate GPU exports, compare outputs, then
run `--verify-cpu` in a separate process on the transferred bundle. Any incompatible
configuration, checkpoint/tokenizer, manifest, corrupt audio or invalid vector
fails explicitly. [Measured acceptance](../experiments/2026-11-05-clap-gpu-validation.md)
records two identical independent GPU runs and CPU/GPU agreement within tolerance.
