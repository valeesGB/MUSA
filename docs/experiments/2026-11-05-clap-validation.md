# CLAP candidate: CPU smoke and portable validation

## State

Recorded earlier CPU observations. Final GPU acceptance and encoder adoption are
recorded in the [subsequent GPU experiment](2026-11-05-clap-gpu-validation.md).
The earlier blockers and pending instructions below describe the CPU-only stage.
[PR #17](https://github.com/valeesGB/MUSA/pull/17) is now open for review, unmerged;
issue #5 remains open pending merge.

## Updated

2026-11-05.

## Related records

[TASK-005](../tasks/TASK-005-clap-validation.md), [RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[candidate specification](../design/clap-candidate-v1.md),
[official-source summary](../literature/laion-clap.md), [experiment index](index.md).

## Question and reproducibility context

Can the pinned candidate deterministically encode a small stratified proxy subset
and reproduce its text vectors from a fresh CPU model and separate process?
CPU validation can answer these questions; it cannot establish GPU readiness or
CPU/GPU agreement.

- Revision: implementation working tree based on `844db93` (updated main after
  issue #4 merged), branch `issue-5-clap-validation`. The retained report records
  hashes of the actual wrapper and script used during inference.
- Inputs: unchanged local `data/processed/fsld_audit/`, verified proxy WAV files,
  and official music checkpoint in `data/models/clap/`. The checkpoint download
  matches published SHA-256 `fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd`.
- Successful environment: Linux x86_64, Python 3.12.14, torch 2.5.1+cu124,
  NumPy 1.26.4, transformers 4.51.3, librosa 0.11.0, soundfile 0.13.1,
  pandas 2.2.3, PyArrow 19.0.1, scipy 1.15.2, numba 0.61.2.
  Complete dependency versions, pinned CLAP source and tokenizer/config fingerprint
  are retained in the [validation report](artifacts/clap-cpu/validation.json).
- Isolated environment used: `/home/giacolees/.cache/musa-clap-venv`.
  Recreate with `uv venv --python 3.12 .venv-clap`, then
  `uv pip sync --python .venv-clap/bin/python requirements/clap.lock` and
  `uv pip install --python .venv-clap/bin/python --no-deps -e .`.
- Candidate settings and selection algorithm: [specification](../design/clap-candidate-v1.md).
  Initial dependency resolution exposed PyArrow 26's NumPy ≥2 requirement;
  constrain the legacy NumPy-1-compatible stack using the committed extra and
  `requirements/clap-constraints.txt`. This did not change source data.

## Commands

Run from the repository root, substituting the recreated environment if needed:

```sh
CLAP_PY=/home/giacolees/.cache/musa-clap-venv/bin/python
CLAP_CHECKPOINT=data/models/clap/music_audioset_epoch_15_esc_90.14.pt
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --device cpu --output-dir data/processed/clap_cpu_2
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --device cpu --output-dir data/processed/clap_cpu_3
"$CLAP_PY" scripts/validate_clap.py \
  --compare-bundles data/processed/clap_cpu_2 data/processed/clap_cpu_3
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --verify-cpu data/processed/clap_cpu_2
"$CLAP_PY" -m pytest tests -q
```

An earlier CPU development export (`clap_cpu_1`) preceded the final package
compatibility fields. The loader rejected it after configuration changed; final
results above use matching configurations in `clap_cpu_2` and `clap_cpu_3`.
This confirms that incompatible artifacts are not silently accepted.

## Outputs and observations

- Final local bundles: `data/processed/clap_cpu_2/` and `clap_cpu_3/`; both contain
  selected sample Parquet/envelope, audio matrix, v1 manifests, selection/audit
  fingerprints and versioned text/environment/check report. Outputs reload and
  validate against authoritative ordered sample IDs and hashes.
- Eight loops, exactly one per role × duration bucket, in canonical input order:
  `fsld:102011`, `fsld:104109`, `fsld:104310`, `fsld:11116`, `fsld:111301`,
  `fsld:11526`, `fsld:121989`, `fsld:132910`. Durations span approximately
  3.997–23.777 seconds. Exact source hashes, rates, frames, durations and paths:
  [selection evidence](artifacts/clap-cpu/selection.json).
- Both runs: audio `(8,512)`, text `(4,512)`, float32, finite, nonzero,
  normalized within absolute `1e-5` (final-run maximum norm error: audio
  `5.960464477539063e-08`, text `0.0`). Each command's repeated audio/text inference
  and freshly constructed CPU text model had maximum absolute difference `0.0`.
- Independent-run comparison: maximum absolute differences `0.0` for audio and
  text. Separate-process CPU query verification of `clap_cpu_2`: `0.0`.
  All comparisons pass `atol=1e-4, rtol=1e-4`.
- [Retained evidence](artifacts/clap-cpu/evidence.json) records bundle fingerprints,
  independent comparison and separate-process CPU compatibility. The report and
  selection JSON are committed; model weights, source audio and local numerical
  bundles remain ignored, reproducible outputs.
- `pytest tests -q`: 127 passed in the pinned environment. The existing acoustic
  short-signal FFT warning remains. Real inference also emits upstream torch's
  future `meshgrid` indexing warning; strict checkpoint loading and checks pass.
- Default GPU command exits `1` at readiness checking, with no GPU bundle created.
  GPU environment acceptance is unavailable and the user cannot reboot now.
  Workstation servicing records are kept outside the repository.
- No LaTeX files changed; no thesis build required.

## GPU acceptance commands (subsequently completed)

Once workstation readiness is restored, use the same environment/checkpoint:

```sh
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --output-dir data/processed/clap_gpu_1
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --output-dir data/processed/clap_gpu_2
"$CLAP_PY" scripts/validate_clap.py \
  --compare-bundles data/processed/clap_gpu_1 data/processed/clap_gpu_2
"$CLAP_PY" scripts/validate_clap.py --checkpoint "$CLAP_CHECKPOINT" \
  --verify-cpu data/processed/clap_gpu_1
```

Require enumeration of both RTX A6000 GPUs, CUDA allocation/computation on each,
two real GPU smoke passes, valid manifests, compatible tokenizer fingerprints,
and measured CPU/GPU vector agreement. Only then adopt settings and check task
acceptance criteria. Do not merge the draft PR while acceptance remains pending.

## Interpretation and limits

These observations demonstrate reproducible CPU numerical encoding and portable
artifact/query compatibility for the tested candidate. They do not measure GPU
behavior, latency, full-proxy extraction or semantic/ranking quality. Role prompts
and catalog strata are encoding coverage, not relevance judgments. Long-input
center cropping discards context and remains an unvalidated quality choice.
