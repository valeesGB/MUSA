# Cached acoustic descriptor proxy extraction

## State

Recorded observations; implementation acceptance complete.
[PR #16](https://github.com/valeesGB/MUSA/pull/16) is open for review; issue #4 remains open.

## Updated

2026-11-05.

## Related records

[TASK-004](../tasks/TASK-004-acoustic-descriptors.md), [baseline](../design/acoustic-descriptors-v1.md),
[experiment index](index.md), [contracts](../design/retrieval-contracts-v1.md).

## Question and reproducibility context

Can the fixed CPU baseline account for every proxy loop, export valid portable
artifacts and reuse successful numerical computations while preserving sources?

- Revision: `3b43fa8cc44895a4ff62a36635ad6aec97312d6b` plus the working-tree
  implementation delivered in commit `4ceaab8` by this task. Extractor source SHA-256:
  `9084ce401c3697c46844d85ab64d1579eb0cb0b16ab67fd4e7a1938c2b299a43`.
  The manifest records the Git base plus `+working-tree`; source hash identifies
  the numerical implementation independently of subsequent documentation commits.
- Inputs: `data/processed/retrieval_contracts/samples.manifest.json` and
  `samples.parquet`, validated against `data/processed/fsld_audit/`.
  Sample manifest SHA-256:
  `a2bb99a7e15fbd1980522fbdedd1161a978c5c24b6fdacfcfdbde12739c361b6`.
  Select proxy memberships in authoritative sample order (400 rows).
- Linux `7.2.5-3-omarchy`, x86_64, glibc 2.44; Python 3.12.14;
  librosa 0.11.0, NumPy 2.5.4, SciPy 1.18.1, SoundFile 0.14.0,
  libsndfile 1.2.2, soxr 1.1.0, numba 0.68.1.
- Settings: [complete baseline](../design/acoustic-descriptors-v1.md), no random seed.
  Numerical configuration SHA-256:
  `e7e584b87371dc7796d33f05c1f7dd8fc2f55e320fe9ad7f7bc218640bfeb9ef`.

## Commands

From the repository root:

```sh
uv pip install --python .venv/bin/python -e '.[dev,audio]'
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q
time OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/extract_acoustic_descriptors.py --output-dir data/processed/acoustic_descriptors/proxy-run-1
time OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/extract_acoustic_descriptors.py --output-dir data/processed/acoustic_descriptors/proxy-run-2
git diff --check
```

The CLI validates both the input sample artifact and completed descriptor artifact.
An additional post-run check loaded both descriptor manifests, called
`validate_artifact(..., samples=proxy, input_root=sample_root)`, required 400 records
with chroma, compared `file_hash` for both outputs, and called `verify_sample_audio`
on proxy-only memberships against `Path('.')`. This rechecks source bytes after
both passes; the extractor verified the same hashes before each cache lookup.

## Outputs and observations

| Measurement | First pass | Second pass |
| --- | --- | --- |
| Accounted rows | 400 | 400 |
| Verified source hashes | 400 | 400 |
| Cache hits | 0 | 400 |
| Computations (audio entries) | 400 | 0 |
| Field failures | 0 | 0 |
| Bash real elapsed seconds | 23.459 | 3.233 |

Both runs exited zero, and both artifact validations passed. Each of BPM,
chroma, LFER, centroid and RMS had zero failures. Tables and manifests were
byte-identical across passes (summary JSON differs by cache statistics).
Descriptor Parquet SHA-256:
`43c1856b400059c23437e0fb37fdf04f072a7f4d4e1ea5417ea500f02ce9af01`.
Post-run verification found all 400 proxy source hashes unchanged.
Generated artifacts/cache remain local under ignored `data/processed/`.

All **104 tests pass**. The intentional ten-sample clip emits librosa's expected
FFT-length warning; centered padding still yields finite RMS and an explicit tempo
failure. Focused tests cover:

- 100 Hz and 2 kHz tones, equal-power mixtures (LFER 0.5 ±0.015),
  centroid tolerances 8/15 Hz and sine RMS tolerance 0.01 amplitude;
- 120 BPM click train within 3 BPM, A440 C-first chroma maximum at bin 9,
  amplitude scaling (RMS relative tolerance 1e-6; chroma absolute 1e-5);
- silence, short/nonfinite/empty inputs, stereo cancellation, 44.1 kHz resampling,
  missing/corrupt sources and independent simulated tempo failure;
- successful rerun reuse, changed configuration, stale hash rejection, corrupt
  cache replacement, failed-field retry, interruption after the first persisted
  entry and successful resume, and separate identities sharing byte-cache results;
- backward-compatible descriptor fixtures, strict 12-value chroma validation,
  valid batch artifacts even with failures, and invalid input fingerprint rejection.

A missing sample-manifest CLI invocation returns nonzero with a clear error.
No LaTeX changed; `make thesis` was not required.

## Interpretation and limits

These observations establish implementation behavior, accounting, cache reuse,
artifact integrity and source preservation for the local proxy. They do not
establish musical tempo accuracy, key estimation, annotation correctness, perceived
relevance or retrieval performance. Timings describe this machine/run and include
validation and I/O; they are not a benchmark. Short clips and mono cancellation
can legitimately lack features. Full-library extraction is deferred to TASK-012.
