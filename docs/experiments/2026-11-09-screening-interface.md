# Experimental musical-role interface verification

## State

Recorded software observations; no classifier-quality validation.

## Updated

2026-11-09.

## Related records

[TASK-036](../tasks/TASK-036-benchmark-classifier-redesign.md),
[design](../design/benchmark-classifiers-v2.md), [experiment index](index.md),
[smoke receipt](artifacts/screening-interface-v1/smoke.json).

## Question and reproducibility context

Does the experimental prompt-blind producer satisfy the prediction interface and
replay contracts? Branch `issue-69-role-interface`, based on main `3a6f519`, with
new screening code in the working tree. The receipt fingerprints scoring, batch,
schema and encoder source files, fixed descriptions, checkpoint, tokenizer and
configuration. No archived PR #68 source or experiment evidence was imported.

Inputs: current retrieval sample manifest and proxy descriptor artifact, verified
against their audit/contract inputs. Eight existing proxy clips use the prior CLAP
smoke inventory solely for bounded duration coverage, including short/repeated and
long/cropped inputs. No classification comparison to catalog roles is computed.
The checked-in receipt includes exact sample/audio and input-manifest hashes,
durations, settings, scores and environment (Python 3.12, pinned CLAP packages,
CUDA device 0). Full runtime metadata is retained in the local prediction ledger.

## Commands

From repository root, using the existing pinned `.venv`:

```sh
uv run pytest tests/test_screening.py -q
uv run pytest -q
uv run python scripts/predict_musical_roles.py \
  --sample-manifest data/processed/retrieval_contracts/samples.manifest.json \
  --descriptor-manifest data/processed/acoustic_descriptors/proxy-run-1/descriptors.manifest.json \
  --audio-root . --input-root data/processed/retrieval_contracts \
  --sample-input-root data/processed/fsld_audit \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --cache data/processed/screening69/cache \
  --output-dir data/processed/screening69/output --device cuda:0 \
  --sample-ids fsld:102011 fsld:104109 fsld:104310 fsld:11116 \
    fsld:111301 fsld:11526 fsld:121989 fsld:132910
# Repeat the identical command for cache replay.
git diff --check
```

## Outputs and observations

- Focused tests: 8 passed. Full suite: 189 passed, two existing warnings
  (Starlette/httpx deprecation and short-input librosa FFT).
- Fixtures cover abstained/predicted/unsupported/failed status, nullable receipts,
  complete vocabulary, invalid decisions/unknown fields and numeric rejection.
  Additional tests cover preserved native diagnostics, descriptors and annotated
  BPM precedence, deterministic injected scoring, serialization, ordered joins,
  duplicate-content identities, corruption/recomputation, tokenizer invalidation,
  hash rejection, partial failures/retry and interruption/replay.
- Final real run: 8 computations, 0 failures; all finite scores, null decisions,
  unconditional abstention and null validation receipts. Replay: 0 computations,
  8 cache hits, 0 failures. Manifest SHA-256 identical on both runs:
  `40bfccb156f8838b8eb4e0bf95631a67917f0518e4132c9cfee1cb47af0c6fda`.
- Local outputs: `data/processed/screening69/output/`; only the compact smoke
  receipt is committed. Real CLAP emits upstream warnings including torch meshgrid;
  these did not prevent inference. A preliminary pass preceded the final expanded
  implementation/device fingerprint; only final configuration evidence is recorded.

## Interpretation and limits

Software criteria are met. Cosine scores are uncalibrated experimental evidence;
no accuracy, threshold, generalization or musical-validity conclusion follows.
CLAP shares the retrieval representation. No training, external-reference validation,
production-label promotion, synthetic identity or generation/pipeline integration
occurs here. Key remains unsupported; native instrument output is absent. The ledger
uses one writer per directory. TASK-031 can consume the sidecar; TASK-029 supplies
future synthetic contracts; TASK-037 must validate actual generated sounds and
establish any decision policy using its designated development/confirmation protocol.
