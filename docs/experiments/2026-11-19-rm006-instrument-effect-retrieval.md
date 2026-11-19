# RM-006 retrieval by instrument and production effect

## State

Recorded comparison for [TASK-055](../tasks/TASK-055-instrument-effect-retrieval.md).

## Updated

2026-11-19.

## Inputs and reproduction

The [frozen protocol](../evaluation/instrument-effect-protocol-v1.md) scheduled
800 attempts. The [separate corpus audit](2026-11-19-rm006-instrument-effect-corpus.md)
verified 160/160 development and 640/640 held-out clips, with 8/8 development and
32/32 held out for each of the 20 instrument/effect labels. The three models
each scored one verified development clip per label against all 64 queries
before ranking the 640 verified held-out WAVs against the same queries. The
64 comprise 60 crossed queries and four instrument-only controls.

Reproduce with the [corpus bundle](artifacts/instrument-effect-v1-corpus/),
the pinned [CLAP runtime](../design/clap-candidate-v1.md) and the [RM-005
alternative runtimes](2026-11-18-rm005-retrieval-alternatives.md). Use one
visible RTX A6000 with local model assets and offline model loading.

```sh
root=data/generated/instrument-effect-v1
out=data/processed/instrument-effect-v1
uv run --no-sync python -m scripts.generate_instrument_effect_corpus "$root" --write-audit

for model in clap mulan clamp3; do
  runtime=".venv-rm005-$model"
  if [ "$model" = clap ]; then
    runtime=.venv-clap
  fi
  CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
    CUBLAS_WORKSPACE_CONFIG=:4096:8 UV_PROJECT_ENVIRONMENT="$runtime" \
    timeout 7200 uv run --no-sync python -m scripts.evaluate_instrument_effect \
      "$root" "$out" --run "$model"
done
uv run --no-sync python -m scripts.evaluate_instrument_effect "$root" "$out" --write-report
```

[Published ranking evidence](artifacts/instrument-effect-v1-retrieval/) saves
method runtimes, development scores, full held-out score vectors and their
sorted orders. Each score vector aligns with the saved candidate ID and WAV
hash catalog. The order lists index that catalog from zero.

```sh
corpus=docs/experiments/artifacts/instrument-effect-v1-corpus
results=docs/experiments/artifacts/instrument-effect-v1-retrieval
sha256sum -c benchmarks/instrument-effect-v1/SHA256SUMS
sha256sum -c "$corpus/SHA256SUMS"
sha256sum -c "$results/SHA256SUMS"
uv run --no-sync python -m scripts.evaluate_instrument_effect "$corpus" "$results"
uv run --no-sync pytest -q
```

Replay recovered the saved metrics and denominators from the released JSON
and compressed rankings without opening WAVs or loading models. The 10 RM-006
fixtures and the full 340-test suite passed, with two existing suite warnings.

## Full-ranking AP and top-five results

AP averages precision at each rank where a prompt match appears. Full-catalog
AP uses all 640 candidates. Within-instrument AP filters the ranking to the
160 clips labeled with the requested instrument and uses that entire ranking.
Each crossed query has 32 relevant clips. The AP columns average the complete
per-query AP values. Precision@5 uses the first five results.

| Method | Within-instrument AP | Full-catalog AP | Precision@5 | Instrument-only AP | Instrument-only precision@5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| CLAP | 33.46% | 25.20% | 23.00% | 56.59% | 45.00% |
| MuQ-MuLan Large | 26.47% | 23.60% | 20.00% | 76.02% | 100.00% |
| CLaMP 3 SAAS | 29.18% | 18.61% | 19.33% | 64.10% | 95.00% |
| Exact prompt labels | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Seeded random | 21.59% | 5.74% | 5.00% | 25.81% | 30.00% |

## How retrieval changes with k

![Hit rate, precision, and recall at every depth for five methods on the full catalog and after filtering to the requested instrument](artifacts/instrument-effect-v1-retrieval/top-k.png)

Hit@k is the share of queries with at least one prompt match in the first
*k* results. For each query, precision@k divides the number of prompt matches in the first
*k* results by *k*. Recall@k divides that same match count by all 32 relevant
clips. The plot averages the rates over the 60 instrument-and-effect queries.
Recall rises as more matches are found. Precision rises or falls depending on
how often the added results match. The vertical line marks *k* = 5.

| CLAP on the full catalog | Queries with a hit | Correct slots across 60 queries | Precision | Recall |
| --- | ---: | ---: | ---: | ---: |
| Top 5 | 30 / 60 (50.00%) | 69 / 300 | 23.00% | 3.59% |
| Top 32 | 53 / 60 (88.33%) | 423 / 1,920 | 22.03% | 22.03% |
| Top 64 | 57 / 60 (95.00%) | 751 / 3,840 | 19.56% | 39.11% |

At *k* = 64 CLAP found nearly eleven times as many matches as at *k* = 5,
even though a smaller share of the displayed results matched. Filtering to
the requested instrument first raises its recall@64 to **50.94%** on these
rankings. That view uses the catalog's prompt instrument labels.

Regenerate the plot from the same saved rankings using the portable corpus
and ranking paths above.

```sh
uv run --no-sync --with 'matplotlib==3.10.7' python -m scripts.plot_instrument_effect_top_k \
  "$corpus" "$results" "$results/top-k.png"
```

## Instrument-only retrieval by depth

![Hit@k, precision@k, and recall@k for the four instrument-only queries on the 640-clip catalog](artifacts/instrument-effect-v1-retrieval/instrument-only-top-k.png)

The four queries each have 160 relevant clips across the five effects. A
match requires the requested instrument. Hit@5 was 2/4 for CLAP and 4/4 for
every other method. MuQ-MuLan and seeded random both found at least one
match for each query, with precision@5 of 100% and 30%, respectively.

Regenerate this plot from the same portable corpus and ranking paths.

```sh
uv run --no-sync --with 'matplotlib==3.10.7' python -m scripts.plot_instrument_effect_top_k \
  "$corpus" "$results" "$results/instrument-only-top-k.png" --instrument-only
```

## Within-instrument AP by effect

| Effect | CLAP | MuQ-MuLan Large | CLaMP 3 SAAS | Exact prompt labels | Seeded random |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dry | 34.65% | 41.36% | 22.03% | 100.00% | 21.95% |
| Hall reverb | 36.44% | 26.00% | 15.62% | 100.00% | 21.37% |
| Delay | 35.57% | 22.80% | 49.72% | 100.00% | 22.29% |
| Low-pass | 31.48% | 28.49% | 35.11% | 100.00% | 20.25% |
| Overdrive | 29.15% | 13.69% | 23.41% | 100.00% | 22.11% |

## Paired model differences

| First model minus second | Within-instrument AP | Full-catalog AP | Precision@5 |
| --- | ---: | ---: | ---: |
| CLAP minus CLaMP 3 SAAS | +4.28 pp | +6.59 pp | +3.67 pp |
| CLAP minus MuQ-MuLan Large | +6.99 pp | +1.61 pp | +3.00 pp |
| MuQ-MuLan Large minus CLaMP 3 SAAS | -2.71 pp | +4.98 pp | +0.67 pp |

## Confusions and matched-seed comparisons

The table shows the most frequent competing prompt effect in the within-instrument
top five. Each target effect contributes 60 slots across four instruments and
three phrasings.

| Target effect | CLAP | MuQ-MuLan Large | CLaMP 3 SAAS |
| --- | --- | --- | --- |
| Dry | Delay (14/60) | Low-pass (21/60) | Low-pass (30/60) |
| Hall reverb | Low-pass (15/60) | Dry (34/60) | Low-pass (29/60) |
| Delay | Dry (20/60) | Dry (24/60) | Low-pass (22/60) |
| Low-pass | Delay (16/60) | Dry (30/60) | Delay (21/60) |
| Overdrive | Dry (15/60) | Dry (25/60) | Low-pass (29/60) |

Each directed effect pair and each five-condition group by target effect
contains 384 complete comparisons (four instruments × three phrasings × 32
seeds), with zero missing. The weakest effects and largest wording spreads
differ by model.

- CLAP: Overdrive versus Dry 48.18%. Lowest five-condition rate 23.70% for Overdrive. Largest within-instrument AP phrasing spread 69.89 percentage points for acoustic-guitar/dry.
  Runtime 50.3 s.
- MuQ-MuLan Large: Overdrive versus Dry 15.62%. Lowest five-condition rate 2.08% for Overdrive. Largest within-instrument AP phrasing spread 45.52 percentage points for acoustic-guitar/dry.
  Runtime 81.2 s.
- CLaMP 3 SAAS: Hall reverb versus Delay 22.92%. Lowest five-condition rate 3.91% for Hall reverb. Largest within-instrument AP phrasing spread 30.01 percentage points for electric-bass/dry.
  Runtime 64.2 s.

## Interpretation and limits

CLAP led within-instrument and full-catalog AP and joint precision@5. Its
primary AP was 11.87 percentage points above the seeded random reference.
MuQ-MuLan led instrument-only AP and put five prompt-matched clips in the top
five for every instrument-only query. Its joint precision@5 fell to 20%,
and overdrive ranked below dry for most of its same-seed comparisons.
CLaMP 3 led on delay and low-pass prompts, but its hall-reverb AP fell 5.75
percentage points below seeded random. Within the CLAP rankings, phrasing
moved dry acoustic guitar AP by 69.89 percentage points.

These observations describe retrieval of prompt labels. Audible effect
presence and instrument identity lack independent judgments. Each seed
produces a separate generated performance per effect. Same-seed comparisons
therefore combine effect intent with performance and other generation
differences. The exact metadata reference uses the relevance labels
directly.
