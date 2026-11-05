# Acoustic descriptors v1

## State

Confirmed CPU baseline, implemented in [acoustics.py](../../src/musa/retrieval/acoustics.py).

## Updated

2026-11-05.

## Related records

[TASK-004](../tasks/TASK-004-acoustic-descriptors.md), [contracts](retrieval-contracts-v1.md),
[run evidence](../experiments/2026-11-05-acoustic-descriptors.md), [decisions](../decisions.md).

## Preprocessing and measurements

Decode the entire source into float64, average channels arithmetically, and resample
to 22,050 Hz using `soxr_hq` (`fix=True`, `scale=False`). No normalization or trimming.
Record original rate, channels, frames and duration. Averaging opposite channels can
produce silence; this is intentional. Preserve source files and authoritative hashes.

Spectral frames use a 2,048-sample Hann window/FFT, hop 512, centered frames and
constant zero padding. All frames, including padded edges, enter temporal means,
except zero-energy frames in the centroid. Values are estimates, with no annotation
or perceptual-accuracy claim.

| Field | Definition and units |
| --- | --- |
| Estimated BPM | Onset strength from a 128-bin Slaney mel power spectrogram, lag 1, max-size 1, mean aggregation and no detrending. Global `feature.tempo`, start BPM 120, std 1, autocorrelation 8 s, maximum 320, mean aggregation. Undefined without onset activity. |
| Chroma | STFT power chroma, 12 bins C through B, tuning fixed to zero, infinity normalization per frame, then temporal mean. Filter defaults frozen with librosa 0.11.0: C-first, ctroct 5, octwidth 2. Dimensionless. |
| LFER | Sum of spectral power in inclusive 20–250 Hz FFT bins divided by summed power in bins from 20 Hz to Nyquist. Dimensionless ratio; undefined for zero denominator. |
| Centroid | Mean of per-frame magnitude-weighted frequency, over frames with nonzero magnitude sum, in Hz. |
| Mean RMS | Mean time-domain frame RMS (unwindowed, float64, same frame size/hop/padding), in linear amplitude units. |

The numerical configuration is emitted by `configuration()` and frozen in each
manifest. It includes extractor source SHA-256, relevant package versions and
libsndfile version. [Tempo](https://librosa.org/doc/0.11.0/generated/librosa.feature.tempo.html),
[chroma](https://librosa.org/doc/0.11.0/generated/librosa.feature.chroma_stft.html) and
[RMS](https://librosa.org/doc/0.11.0/generated/librosa.feature.rms.html) follow the
versioned librosa APIs. Onset/FFT defaults are captured by explicit settings and
the pinned version. Changing numerical implementation or dependencies changes the
configuration hash.

## Failures, cache and artifacts

Each selected sample retains a row and all five measurements with provenance.
Each field succeeds or records its own failure; silence yields RMS zero with the
other four undefined. Reject empty/nonfinite decoded data. Missing/corrupt audio
and source hash mismatches fail all fields. Hash mismatches require refreshed
sample inputs, rather than adopting changed audio. No NaN/Infinity is serialized.

Read source bytes once, verify SHA-256, then decode that same snapshot. Cache keys
combine authoritative audio hash and configuration hash; byte-duplicate sounds
share numerical computations while keeping distinct identities. Numerical cache
entries contain validated measurements and intrinsic audio metadata; sample IDs,
paths and provenance are attached when building artifact rows. Invalid cache
entries are recomputed; successful fields are retained and failed fields retried.
Atomic replacement prevents partial JSON entries on interruption. Completed
per-audio entries allow interrupted batches to resume; stray temporary files are
ignored. Output table and JSON files are individually replaced atomically. A
batch interrupted between table and manifest writes must be rerun; validators
reject mismatched old manifests. Concurrent writers to one output directory are
not supported.

The existing Parquet envelope and manifest retain ordered IDs/hashes, producer
Git revision, full settings, original audio metadata, and input sample table and
manifest fingerprints. The sample manifest transitively records audited catalog
fingerprints; validate it against its own input root on every run. Validate the
completed descriptor artifact against selected authoritative samples. Chroma is
optional in legacy contracts, but every row from this extractor includes it.

## Batch command

Install `uv pip install -e '.[dev,audio]'`, then from the repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/extract_acoustic_descriptors.py \
  --sample-manifest data/processed/retrieval_contracts/samples.manifest.json \
  --sample-root data/processed/retrieval_contracts \
  --input-root data/processed/fsld_audit --audio-root . --catalog proxy \
  --cache-dir data/processed/acoustic_cache \
  --output-dir data/processed/acoustic_descriptors/proxy
```

Build the prerequisite sample artifact with `scripts/validate_retrieval_contracts.py`
when absent. `--sample-root` resolves sample-table paths; `--input-root` resolves
that sample manifest's audit inputs. Descriptor input references resolve under
`--sample-root`; keep the supplied sample manifest there. `--audio-root` resolves
catalog audio paths. Outputs/cache must not contain source inputs. Sample failures
are counted and do not stop the batch; invalid inputs/artifacts return nonzero.
