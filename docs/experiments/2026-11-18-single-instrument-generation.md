# Single-instrument pilot generation

## State

Recorded generation and integrity audit for [TASK-048](../tasks/TASK-048-single-instrument-generation.md).

## Updated

2026-11-18.

## Reproduction

Use the [frozen protocol](../evaluation/single-instrument-protocol-v1.md),
existing [isolated generator runtime](../design/audio-generation-v1.md) and a
fresh local bundle path for an independent rerun. The original run used:

```sh
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  UV_PROJECT_ENVIRONMENT=.venv-generation uv run --no-sync \
  python -m scripts.generate_instrument_pilot data/generated/single-instrument-v1 \
  --snapshot "$(cat data/models/stable-audio-3/snapshot-path.txt)"
uv run --no-sync python -m scripts.generate_instrument_pilot data/generated/single-instrument-v1
```

## Observations

All 96 attempts produced usable, finite FLOAT WAV audio. Each of the four
instruments has 8 development and 16 held-out clips. File and decoded PCM
hashes and format verified on a separate invocation. There were zero
cross-split PCM hash collisions. The local bundle occupied 324 MiB and the
ledger recorded 85.8 seconds of generation stage time after adapter preflight.

Ledger SHA-256: `95ee3f1cce87d520d864c4542e0921267cb623139fde15519e714ca037a40894`.
Generator receipt SHA-256: `c05c6f3521170e13506d66bca0f4391b67dfb16bdf28f94df506fcb051827a50`.

The WAVs and attempt inventory are under the ignored local bundle. The target
instrument is request intent. The integrity audit supplies no acoustic
instrument identity judgment.
