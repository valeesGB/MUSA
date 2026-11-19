# RM-006 instrument and effect corpus

## State

Recorded generation and technical audit for [TASK-054](../tasks/TASK-054-instrument-effect-corpus.md).

## Updated

2026-11-19.

## Reproduction

Use the [frozen protocol](../evaluation/instrument-effect-protocol-v1.md) and
[Stable Audio 3 runtime](../design/audio-generation-v1.md). The run exposed
one RTX A6000 with driver 615.78.08 and used local model assets.

```sh
root=data/generated/instrument-effect-v1
sha256sum -c benchmarks/instrument-effect-v1/SHA256SUMS
uv run --no-sync python -m scripts.freeze_instrument_effect_protocol
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  UV_PROJECT_ENVIRONMENT=.venv-generation uv run --no-sync \
  python -m scripts.generate_instrument_effect_corpus "$root" \
    --snapshot "$(cat data/models/stable-audio-3/snapshot-path.txt)" --write-audit
uv run --no-sync python -m scripts.generate_instrument_effect_corpus "$root" --write-audit
sha256sum -c docs/experiments/artifacts/instrument-effect-v1-corpus/SHA256SUMS
```

The [portable evidence](artifacts/instrument-effect-v1-corpus/) contains all
attempts, per-cell yield, collision and gate findings, and the generator
configuration. The local bundle holds the WAVs and full runtime receipt.

## Observations

All 800 requests produced usable audio. The 160 development attempts finished
before the 640 held-out attempts. Each instrument/effect cell yielded 8/8
development and 32/32 held-out clips. The generation stage recorded
593.5 seconds after preflight. All 800 WAVs passed file hash, FLOAT format,
and decoded PCM verification on a separate audit invocation.

The audit found zero WAV or PCM collisions, cross-split duplicates,
conflicting labels, hash failures and held-out labels with zero positives.
The full held-out catalog is eligible for scoring. The gate fixtures also
exercise each blocking condition and preserve same-split same-label duplicates
in the collision inventory.

The labels record what the generation prompts asked for. Audible effect
presence remains unverified, and clips sharing a seed were generated
separately for each effect.
