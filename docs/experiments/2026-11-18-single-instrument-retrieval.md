# Single-instrument pilot retrieval

## State

Recorded [TASK-050](../tasks/TASK-050-single-instrument-retrieval.md) experiment
with prompt-derived relevance on generated audio.

## Updated

2026-11-18.

## Inputs and execution

[Generation evidence](2026-11-18-single-instrument-generation.md) reconciles all
96 frozen attempts. The 64 held-out clips include 16 per class. The encoder
received audio waveforms and the 12 frozen query strings. Prompt targets were
joined after CLAP ranking, and the exact metadata reference accessed them
directly.

Use the [CLAP lock and frozen encoder](../design/clap-candidate-v1.md). The run
used offline inference on one A6000. The published rankings carry the
tokenizer fingerprint, protocol receipt, ledger hash and assessment hash.

```sh
uv run --no-sync python -m scripts.assess_instrument_pilot data/generated/single-instrument-v1
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  UV_PROJECT_ENVIRONMENT=.venv-clap uv run --no-sync \
  python -m scripts.evaluate_instrument_pilot data/generated/single-instrument-v1 \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt --device cuda
uv run --no-sync python -m scripts.evaluate_instrument_pilot data/generated/single-instrument-v1
```

The [published evidence](artifacts/single-instrument-v1/) includes all 36 full
rankings, the frozen-plan ledger, per-clip assessor dispositions and metrics.
Replay from the checked-in artifacts verifies the joins and metrics without
inference or access to the local WAV bytes. The local replay above also
verifies the WAV bytes and decoded PCM hashes. Both replays agreed.

```sh
sha256sum -c docs/experiments/artifacts/single-instrument-v1/SHA256SUMS
uv run --no-sync python -m scripts.evaluate_instrument_pilot \
  docs/experiments/artifacts/single-instrument-v1 --metadata-only
```

## Observations

| Method | Macro precision@5 | Macro recall@5 |
| --- | ---: | ---: |
| CLAP | 0.9500 | 0.296875 |
| Exact prompt metadata | 1.0000 | 0.312500 |
| Seeded random | 0.3167 | 0.098958 |

| Class | CLAP precision@5 | CLAP recall@5 |
| --- | ---: | ---: |
| Acoustic drum kit | 0.8000 | 0.250000 |
| Acoustic guitar | 1.0000 | 0.312500 |
| Electric bass | 1.0000 | 0.312500 |
| Piano | 1.0000 | 0.312500 |

Every method returned five clips per query. With 16 prompt-derived positives
per class, the maximum recall@5 is 5/16. Results aggregate the three phrasings
per class before macro averaging. Under the frozen reference feasibility
decision, all five judgments per ranking are unknown and precision bounds are
[0, 1]. These results measure retrieval against generation intent. Actual
instrument identity and assessor calibration remain unsupported.
