# CLAP GPU validation and encoder acceptance

## State

Recorded observations; all TASK-005 acceptance criteria met. Encoder settings are
adopted for TASK-006. PR #17 is open for review, unmerged; issue #5 remains open
until merge. No retrieval-quality result is implied.

## Updated

2026-11-05.

## Related records

[TASK-005](../tasks/TASK-005-clap-validation.md), [RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[adopted encoder settings](../design/clap-candidate-v1.md),
[earlier CPU evidence](2026-11-05-clap-validation.md), [experiment index](index.md),
[PR #17](https://github.com/valeesGB/MUSA/pull/17).

## Question and reproducibility context

Does the pinned music CLAP encoder run reproducibly on the workstation GPU, export
valid portable artifacts, and reproduce its English query vectors on CPU?

- Tested revision: clean `2ccbc7f2268349a8f0f4ac371fbb84c7e0df2647` on
  `issue-5-clap-validation`; no implementation changes were needed for acceptance.
- Inputs: unchanged audited catalogs in `data/processed/fsld_audit`, eight
  deterministically selected proxy WAV files and the verified official checkpoint
  in `data/models/clap/music_audioset_epoch_15_esc_90.14.pt`.
  [Selection](artifacts/clap-gpu/selection.json) records exact IDs, hashes, rates,
  frames, durations, ordering and audit input fingerprints.
- Environment: two NVIDIA RTX A6000 GPUs (49,140 MiB each), driver 615.78.08;
  inference uses `cuda:0`. Python 3.12.14, torch 2.5.1+cu124, CUDA runtime 12.4,
  cuDNN 90100. Complete package versions, platform and pinned model/tokenizer
  fingerprints are in the [first report](artifacts/clap-gpu/validation.json)
  and [second report](artifacts/clap-gpu/repeat.validation.json).
- Isolated interpreter: `/home/giacolees/.cache/musa-clap-venv/bin/python`;
  recreate with `requirements/clap.lock` as described in the root README.
- Exact preprocessing, checkpoint/tokenizer revisions, precision, seed 42,
  evaluation/inference policy and normalization are defined by
  [encoder v1](../design/clap-candidate-v1.md). Configuration SHA-256:
  `5518d8402fca17d85ff9b22e15cbc0022b91cc6b03c0a6be76643236d0def74d`.

## Commands

From the repository root:

```sh
CLAP_PY=/home/giacolees/.cache/musa-clap-venv/bin/python
CLAP_CHECKPOINT=data/models/clap/music_audioset_epoch_15_esc_90.14.pt
nvidia-smi --query-gpu=name,uuid,driver_version --format=csv,noheader
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --output-dir data/processed/clap_gpu_1
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --output-dir data/processed/clap_gpu_2
"$CLAP_PY" scripts/validate_clap.py \
  --compare-bundles data/processed/clap_gpu_1 data/processed/clap_gpu_2
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --verify-cpu data/processed/clap_gpu_1
cp -a data/processed/clap_gpu_1 /tmp/musa-clap-gpu-portable
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --verify-cpu /tmp/musa-clap-gpu-portable
"$CLAP_PY" -m pytest tests -q
```

Each export first requires both GPUs to enumerate, allocate CUDA tensors and
complete a sum plus synchronization on each. Both separate export processes run
real audio/text inference twice and construct a fresh CPU model for text checks.
Use fresh output directories when reproducing; existing bundles are never overwritten.

## Outputs and observations

- Both GPUs enumerated successfully. Both allocation/computation checks passed
  in each run; exact device UUIDs and driver are retained in both reports.
- Both exports exited `0` with acceptance `passed`, complete `(8,512)` float32
  audio and `(4,512)` text matrices, finite/nonzero vectors and normalized rows.
  Maximum absolute norm error for both modalities in both runs:
  `5.960464477539063e-08`, below absolute `1e-5`.
- Within each GPU run, repeated audio and text vectors were identical: maximum
  absolute differences `0.0`. Across the two independent runs, audio and text
  differences were also `0.0`.
- GPU/CPU text agreement in both exports: maximum absolute difference
  `1.30385160446167e-07`; all coordinates pass `atol=1e-4, rtol=1e-4`.
- Separate-process CPU text encoding passed against the first GPU bundle with
  the same maximum difference. The copied bundle under `/tmp` also passed,
  verifying that output/input manifest paths resolve from the transferred root.
  Tokenizer/configuration fingerprints match CPU/GPU.
- Both portable sample/embedding manifests reload and validate; all ordered
  sample IDs and source hashes remain aligned. No source audio was modified.
- `pytest tests -q`: 127 passed, one existing short-signal FFT warning.
  Upstream torch's future `meshgrid` indexing warning also occurs during model
  construction and does not prevent successful inference or strict loading.
- [Evidence summary](artifacts/clap-gpu/evidence.json) records both bundle file
  fingerprints, independent-run comparison and separate-process/copied CPU checks.
  Reports/selection are committed; numerical bundles remain under ignored
  `data/processed/`, with weights and source audio outside version control.
- No LaTeX changes; no thesis build required.

## Interpretation and limits

These measured checks satisfy TASK-005 and justify freezing this checkpoint and
its deterministic settings for TASK-006: official music recommendation plus real
GPU numerical validity, repeatability, artifact integrity and CPU compatibility.
The retained `clap-candidate-1` configuration tag remains unchanged to preserve
artifact compatibility; adoption is recorded in design/decisions, not a numerical
configuration change.

This is a smoke test of eight loops and four fixed prompts. It does not establish
semantic quality, annotation validity, retrieval performance, latency, full-proxy
extraction coverage, or cross-platform determinism. The centered 10-second crop
loses context; its quality relative to other crops/fusion is not measured.
Full-proxy extraction and exact dense retrieval remain TASK-006.
