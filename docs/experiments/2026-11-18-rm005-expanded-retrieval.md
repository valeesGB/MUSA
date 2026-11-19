# Expanded RM-005 retrieval

## State

[TASK-052](../tasks/TASK-052-rm005-expanded-retrieval.md) follows the
[original alternative benchmark](2026-11-18-rm005-retrieval-alternatives.md).

## Updated

2026-11-19.

## Inputs

The [expanded protocol](../../benchmarks/single-instrument-expanded-v1/)
keeps the 12 query strings, 32 development clips, and 64 held-out clips from
the original pilot. It adds 64 new held-out attempts. Each of the four
instruments uses seeds 124–139 with the same ten-second Stable Audio 3 Medium
configuration and prompt template. The expanded catalog has 32 prompt targets
per class. The score and tie rules stay the same, with recall@16 and recall@32
added to precision@5, recall@5 and full average precision.

## Reproduction

Run from the repository root with the original pilot bundle and the pinned
model assets and environments from the original
[generation](2026-11-18-single-instrument-generation.md) and
[retrieval](2026-11-18-rm005-retrieval-alternatives.md) experiments.

```sh
protocol=single-instrument-expanded-v1
root="data/generated/$protocol"
results="data/processed/$protocol"
export CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
UV_PROJECT_ENVIRONMENT=.venv-generation uv run --no-sync \
  python -m scripts.generate_instrument_pilot "$root" --protocol "$protocol" \
  --inherit data/generated/single-instrument-v1 \
  --snapshot "$(cat data/models/stable-audio-3/snapshot-path.txt)"
uv run --no-sync python -m scripts.assess_instrument_pilot "$root" --protocol "$protocol"
UV_PROJECT_ENVIRONMENT=.venv-clap timeout 2h uv run --no-sync \
  python -m scripts.evaluate_instrument_pilot "$root" --protocol "$protocol" \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt --device cuda
for model in panns mulan clamp3; do
  CUBLAS_WORKSPACE_CONFIG=:4096:8 UV_PROJECT_ENVIRONMENT=".venv-rm005-$model" \
    timeout 2h uv run --no-sync python -m scripts.evaluate_instrument_alternatives \
    "$root" "$results" --protocol "$protocol" --run "$model"
done
uv run --no-sync python -m scripts.evaluate_instrument_alternatives \
  "$root" "$results" --protocol "$protocol" --write-report
```

[Published evidence](artifacts/single-instrument-expanded-v1/) includes the
ledger, assessment, rankings and reports. WAVs and checkpoints stay local.

```sh
evidence=docs/experiments/artifacts/single-instrument-expanded-v1
sha256sum -c benchmarks/single-instrument-expanded-v1/SHA256SUMS
sha256sum -c "$evidence/SHA256SUMS"
uv run --no-sync python -m scripts.evaluate_instrument_alternatives \
  "$evidence" "$evidence" --protocol single-instrument-expanded-v1
uv run pytest
```

## Observations

All 64 additions produced usable FLOAT WAVs in 62.4 seconds of generation
stage time. WAV and decoded PCM hashes verified for all 160 clips. All PCM
hashes were unique, and the 96 inherited attempt records matched the original
published ledger exactly.

Each of the six methods produced 12 rankings of 128 candidates. Each
alternative passed its four-clip development smoke test. PANNs, MuQ-MuLan,
and CLaMP 3 took 9.9 s, 30.1 s, and 25.3 s respectively, including asset
checks, loading and inference. Artifact-only replay and local baseline replay
agreed. The original pilot and comparison artifacts passed their checksums.
The full test suite passed 330 tests with two existing warnings.

### Macro averages

| System | Precision@5 | Recall@5 | Recall@16 | Recall@32 | AP |
| --- | ---: | ---: | ---: | ---: | ---: |
| CLAP | 93.33% | 14.58% | 47.40% | 86.20% | 91.62% |
| MuQ-MuLan Large | 91.67% | 14.32% | 46.61% | 85.68% | 90.56% |
| CLaMP 3 SAAS | 98.33% | 15.36% | 47.14% | 75.26% | 84.40% |
| PANNs Cnn14 (fixed vocabulary) | 100.00% | 15.62% | 50.00% | 96.09% | 98.97% |
| Exact prompt metadata | 100.00% | 15.62% | 50.00% | 100.00% | 100.00% |
| Seeded random | 20.00% | 3.12% | 11.98% | 27.86% | 27.92% |

### Retrieval by depth

![Hit@k, precision@k and recall@k for the six RM-005 methods on 128 held-out clips](artifacts/single-instrument-expanded-v1/top-k.png)

The curves average all 12 queries across the four instruments. Hit@k counts a
query once if its first *k* results contain at least one prompt match.
Precision@k divides matches by *k*. Recall@k divides matches by the 32 relevant
clips for that query. The vertical line marks *k* = 5.

CLAP, CLaMP 3, PANNs, and exact prompt labels found at least one match for all
12 queries by rank 5. MuQ-MuLan did so for 11 and seeded random for 9. By rank
10, all six methods reached 12 of 12, so precision and recall show how many
matches they returned beyond the first hit. The AP table above uses the full
128-clip rankings.

Regenerate the plot from the saved rankings using the evidence path from the
replay commands.

```sh
uv run --no-sync --with 'matplotlib==3.10.7' python -m scripts.plot_instrument_top_k \
  "$evidence" "$evidence/top-k.png"
```

### Acoustic drum kit

| System | Precision@5 | Recall@5 | Recall@16 | Recall@32 | AP |
| --- | ---: | ---: | ---: | ---: | ---: |
| CLAP | 73.33% | 11.46% | 40.62% | 62.50% | 71.86% |
| MuQ-MuLan Large | 100.00% | 15.62% | 50.00% | 70.83% | 84.36% |
| CLaMP 3 SAAS | 100.00% | 15.62% | 44.79% | 48.96% | 63.90% |
| PANNs Cnn14 (fixed vocabulary) | 100.00% | 15.62% | 50.00% | 100.00% | 100.00% |
| Exact prompt metadata | 100.00% | 15.62% | 50.00% | 100.00% | 100.00% |
| Seeded random | 13.33% | 2.08% | 13.54% | 26.04% | 25.80% |

CLaMP 3 led the free-text systems at five results. CLAP led them on full AP
and recall@32. All three alternatives filled the acoustic drum kit top five
with prompt matches, but their recall@32 ranged from 48.96% to 100%. MuQ-MuLan
had the highest free-text drum-kit AP and recall@32.

## Interpretation and limits

Five returned clips can cover at most 5/32 = 15.625% of a class. Recall@16
has a 50% ceiling and recall@32 can reach 100%. Compare precision@5 and AP
across corpus sizes, and use recall at the same fraction of the class size
when comparing how much of a class is covered. The larger corpus embeds all
64 original held-out clips, so the two runs share observations.

PANNs uses fixed AudioSet tags and repeats each tag's ranking across all
three phrasings. Relevance is generation prompt intent. Independent judgments
of the clips' instruments remain unavailable.
