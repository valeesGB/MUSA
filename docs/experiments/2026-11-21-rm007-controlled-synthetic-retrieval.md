# RM-007 controlled synthetic music production retrieval

## State

Recorded comparison and artifact-only replay verification for
[TASK-058](../tasks/TASK-058-controlled-synthetic-retrieval.md).

## Updated

2026-11-21.

## Inputs and reproduction

The [frozen protocol](../evaluation/controlled-synthetic-protocol-v1.md) defines
25 dry profiles crossed with 5 production effects (`125` conditions) and uses
each condition's single canonical English production prompt both to select the
deterministic render recipe and to query each retriever. The
[separate corpus audit](2026-11-21-rm007-controlled-synthetic-corpus.md)
verified all `125/125` development (`seed 300`) and `250/250` held-out
(`seeds 301, 302`) `48 kHz` mono IEEE `FLOAT` WAV clips with zero collisions
and fixed frame counts across all five effect variants of every dry stem.

All three models were executed offline (`HF_HUB_OFFLINE=1`,
`TRANSFORMERS_OFFLINE=1`, `CUBLAS_WORKSPACE_CONFIG=:4096:8`, `FP32`,
deterministic algorithms, TF32 disabled) using the exact SHA-256-pinned
RM-005/RM-006 checkpoints and runtimes on one **NVIDIA GeForce RTX 4070**
(`12,282 MiB` VRAM, CUDA `12.4`, Python `3.12.3`, WSL2 Linux). Each model passed
its 125-clip development smoke check before ranking all 250 held-out clips
against all 125 canonical prompts:

- **CLAP:** `34.00 s` wall time
- **MuQ-MuLan Large:** `47.79 s` wall time
- **CLaMP 3 SAAS:** `33.97 s` wall time

Reproduce artifact-only metric replay and plot regeneration from the
[published retrieval evidence](artifacts/controlled-synthetic-v1-retrieval/)
without opening WAVs or loading model weights:

```sh
corpus=docs/experiments/artifacts/controlled-synthetic-v1-corpus
results=docs/experiments/artifacts/controlled-synthetic-v1-retrieval
shasum -a 256 -c benchmarks/controlled-synthetic-v1/SHA256SUMS
shasum -a 256 -c "$corpus/SHA256SUMS"
shasum -a 256 -c "$results/SHA256SUMS"
uv run --no-sync python -m scripts.evaluate_controlled_synthetic "$corpus" "$results"
PYTHONPATH=src:. uv run --no-sync --with 'matplotlib==3.10.7' python -m scripts.plot_controlled_synthetic_top_k \
  "$corpus" "$results" "$results/top-k.png" --partial-output "$results/partial-attributes.png"
```

Replay reproduced `metrics.json` (`sha256: 1ebefcec6a6720fd787bd649c27e922596c3d083db69e39dd3a75adfe682b7ba`)
and all denominators identically without model inference or WAV access (the five
saved `.json.gz` ranking files are unchanged from TASK-058).

## Overall results (250-clip held-out catalog, 125 queries, 2 matches/query)

A query counts as a hit at `k` if at least one of its top-`k` results satisfies
every requested attribute. Effect-only AP filters each full ranking to the
query's matched dry profile (`10` candidates: `5 effects * 2 seeds`, `2`
positives) and computes AP over all 10 candidates.

| Method | Hit@1 | Hit@5 | Hit@10 | Recall@1 | Recall@5 | Recall@10 | Precision@1 | Precision@5 | Precision@10 | Full AP | Effect-only AP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CLAP** | **16.00%** | **40.00%** | **56.80%** | **8.00%** | **32.80%** | **49.60%** | **16.00%** | **13.12%** | **9.92%** | **28.76%** | **62.11%** |
| **MuQ-MuLan Large** | 6.40% | 24.80% | 36.00% | 3.20% | 18.80% | 31.20% | 6.40% | 7.52% | 6.24% | 15.46% | 41.54% |
| **CLaMP 3 SAAS** | 4.80% | 16.00% | 26.40% | 2.40% | 11.20% | 20.40% | 4.80% | 4.48% | 4.08% | 11.27% | 43.89% |
| Exact recipe labels | 100.00% | 100.00% | 100.00% | 50.00% | 100.00% | 100.00% | 100.00% | 40.00% | 20.00% | 100.00% | 100.00% |
| Seeded random | 0.00% | 4.80% | 12.80% | 0.00% | 2.40% | 6.40% | 0.00% | 0.96% | 1.28% | 3.00% | 39.17% |

### Correct-result counts across 125 queries

| Method | Top 1 (hits / correct) | Top 5 (hits / correct) | Top 10 (hits / correct) |
| --- | ---: | ---: | ---: |
| CLAP | 20/125 · 20/125 | 50/125 · 82/625 | 71/125 · 124/1,250 |
| MuQ-MuLan Large | 8/125 · 8/125 | 31/125 · 47/625 | 45/125 · 78/1,250 |
| CLaMP 3 SAAS | 6/125 · 6/125 | 20/125 · 28/625 | 33/125 · 51/1,250 |
| Exact recipe labels | 125/125 · 125/125 | 125/125 · 250/625 | 125/125 · 250/1,250 |
| Seeded random | 0/125 · 0/125 | 6/125 · 6/625 | 16/125 · 16/1,250 |

## Retrieval by depth (`k = 1..250` full catalog, `k = 1..10` effect-only)

![Hit@k, Precision@k, and Recall@k by depth across full held-out catalog and matched dry profile](artifacts/controlled-synthetic-v1-retrieval/top-k.png)

## Per-effect summary (`Effect-only AP` / `Hit@10` / `Full AP`)

| Effect | CLAP EffAP | CLAP Hit@10 | CLAP FullAP | MuLan EffAP | MuLan Hit@10 | CLaMP 3 EffAP | CLaMP 3 Hit@10 | Random EffAP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `hall_reverb` | **92.13%** | **88.00%** | **44.61%** | 39.50% | 28.00% | 53.06% | 32.00% | 37.20% |
| `delay` | **86.17%** | **68.00%** | **38.95%** | 40.20% | 40.00% | 46.77% | 40.00% | 35.30% |
| `overdrive` | **55.60%** | 52.00% | 25.02% | 53.47% | **56.00%** | 47.40% | 20.00% | 42.16% |
| `dry` | **44.20%** | **48.00%** | **23.48%** | 38.33% | 44.00% | 32.30% | 28.00% | 42.29% |
| `low_pass` | 32.44% | **28.00%** | **11.75%** | 36.19% | 12.00% | **39.89%** | 12.00% | 38.90% |

## Instrument × form breakdown (`Hit@10` / `Full AP` / `Effect-only AP`)

| Slice | CLAP | MuQ-MuLan Large | CLaMP 3 SAAS |
| --- | --- | --- | --- |
| `percussion:loop` | 60.00% / 22.90% / 71.71% | **68.00%** / **31.27%** / 49.76% | 48.00% / 21.13% / 39.38% |
| `percussion:one_shot` | **90.00%** / **62.90%** / **73.83%** | 5.00% / 3.40% / 44.80% | 5.00% / 1.84% / 44.51% |
| `synth_bass:loop` | 60.00% / **26.98%** / **58.03%** | **65.00%** / 23.26% / 36.51% | 55.00% / 20.18% / 43.48% |
| `synth_bass:one_shot` | **60.00%** / **22.60%** / **66.09%** | 25.00% / 9.38% / 46.51% | 5.00% / 3.85% / 38.53% |
| `synth_pluck:loop` | 35.00% / **22.69%** / **46.85%** | **45.00%** / 18.84% / 33.17% | 40.00% / 17.24% / 46.26% |
| `synth_pluck:one_shot` | **35.00%** / **15.97%** / **53.72%** | 0.00% / 2.64% / 36.41% | 0.00% / 0.90% / 52.27% |

## Same-seed controlled effect comparisons (250 complete 5-condition groups)

Each group compares the target effect score against the maximum score of the
four competing effects derived from the **exact same dry stem and seed**
(zero missing pairs; `wins = 1`, `ties = 0.5`, `losses = 0`):

| Method | Overall 5-way win credit | `hall_reverb` | `delay` | `overdrive` | `dry` | `low_pass` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **CLAP** | **48.80%** (122W / 0T / 128L) | **88.00%** | **78.00%** | **38.00%** | **28.00%** | 12.00% |
| **CLaMP 3 SAAS** | 25.60% (64W / 0T / 186L) | 42.00% | 28.00% | 28.00% | 10.00% | **20.00%** |
| **MuQ-MuLan Large** | 21.60% (54W / 0T / 196L) | 22.00% | 20.00% | 36.00% | 12.00% | 18.00% |
| Exact recipe labels | 100.00% (250W / 0T / 0L) | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Seeded random | 21.20% (53W / 0T / 197L) | 18.00% | 18.00% | 24.00% | 28.00% | 18.00% |

CLAP directed same-seed pairwise win rates (50 complete pairs per cell):
- `hall_reverb`: `100%` vs `low_pass`, `100%` vs `overdrive`, `98%` vs `dry`, `90%` vs `delay`.
- `delay`: `100%` vs `dry`, `100%` vs `low_pass`, `94%` vs `overdrive`, `82%` vs `hall_reverb`.
- `overdrive`: `92%` vs `low_pass`, `76%` vs `dry`, `60%` vs `hall_reverb`, `52%` vs `delay`.
- `dry`: `58%` vs `hall_reverb`, `44%` vs `delay`, `44%` vs `low_pass`, `42%` vs `overdrive`.
- `low_pass`: `62%` vs `dry`, `42%` vs `hall_reverb`, `42%` vs `overdrive`, `32%` vs `delay`.

## Paired model differences (shared query IDs, `N = 125`)

| Comparison | Δ Hit@1 | Δ Hit@5 | Δ Hit@10 | Δ Recall@5 | Δ Recall@10 | Δ Full AP | Δ Effect-only AP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `clap − mulan` | +9.60 pp | +15.20 pp | +20.80 pp | +14.00 pp | +18.40 pp | +13.31 pp | +20.57 pp |
| `clap − clamp3` | +11.20 pp | +24.00 pp | +30.40 pp | +21.60 pp | +29.20 pp | +17.49 pp | +18.22 pp |
| `mulan − clamp3` | +1.60 pp | +8.80 pp | +9.60 pp | +7.60 pp | +10.80 pp | +4.19 pp | −2.35 pp |

## Partial-attribute decomposition (`TASK-063`, artifact-only replay)

To diagnose where strict conjunctive matching (`exact`) loses matches,
`partial_attribute_diagnostics` evaluates `Hit@1`, `Hit@5`, and `Hit@10` for
each individual attribute across all applicable queries (`N = 125` universal;
`N = 65` loop tempo/groove; `N = 40` melodic loop key; `N = 60` one-shot
pitch/voice) directly from the unchanged saved rankings.

![Partial-attribute Hit@10 decomposition across universal and applicable-subset attributes](artifacts/controlled-synthetic-v1-retrieval/partial-attributes.png)

### Partial-attribute `Hit@1` (top-1 candidate satisfies attribute)

| Method | Inst (`125`) | Form (`125`) | Inst+Form (`125`) | Dry Profile (`125`) | Effect (`125`) | Exact (`125`) | Tempo (`65`) | Groove (`65`) | Key (`40`) | Pitch/Voice (`60`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CLAP** | **95.20%** | **96.80%** | **92.00%** | **35.20%** | **44.80%** | **16.00%** | 35.38% | 36.92% | 40.00% | **38.33%** |
| **MuQ-MuLan Large** | 76.80% | 64.00% | 46.40% | 32.80% | 21.60% | 6.40% | **83.08%** | **67.69%** | **57.50%** | 6.67% |
| **CLaMP 3 SAAS** | 61.60% | 51.20% | 34.40% | 26.40% | 25.60% | 4.80% | 70.77% | 64.62% | 37.50% | 5.00% |
| Exact recipe labels | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Seeded random | 27.20% | 50.40% | 12.00% | 1.60% | 16.80% | 0.00% | 23.08% | 9.23% | 5.00% | 1.67% |

### Partial-attribute `Hit@10` (at least one top-10 candidate satisfies attribute)

| Method | Inst (`125`) | Form (`125`) | Inst+Form (`125`) | Dry Profile (`125`) | Effect (`125`) | Exact (`125`) | Tempo (`65`) | Groove (`65`) | Key (`40`) | Pitch/Voice (`60`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CLAP** | **100.00%** | **100.00%** | **100.00%** | **90.40%** | 75.20% | **56.80%** | 92.31% | 89.23% | **95.00%** | **93.33%** |
| **MuQ-MuLan Large** | 96.00% | 95.20% | 89.60% | 61.60% | 71.20% | 36.00% | 90.77% | 90.77% | 92.50% | 31.67% |
| **CLaMP 3 SAAS** | 84.80% | 76.80% | 66.40% | 59.20% | 75.20% | 26.40% | **93.85%** | **93.85%** | **95.00%** | 23.33% |
| Exact recipe labels | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% | 100.00% |
| Seeded random | 100.00% | 100.00% | 84.80% | 37.60% | 89.60% | 12.80% | 63.08% | 53.85% | 40.00% | 36.67% |

Key diagnostic findings:
- **Synthetic stems are recognizable:** At `k = 1`, CLAP identifies the right
  instrument (`95.20%`) and loop/one-shot form (`96.80%`); by `k = 10`, CLAP
  reaches `100.00%` on `instrument + form` and `90.40%` on the exact dry
  profile (vs. `37.60%` random).
- **Complementary loop vs. one-shot profiles:** At `k = 1`, MuQ-MuLan Large and
  CLaMP 3 SAAS actually outperform CLAP on loop tempo (`83.08%` and `70.77%` vs.
  `35.38%`) and loop groove (`67.69%` and `64.62%` vs. `36.92%`), but collapse
  on one-shot pitch/voice (`6.67%` and `5.00%` vs. CLAP's `38.33%` at `k = 1`;
  `31.67%` and `23.33%` vs. `93.33%` at `k = 10`).
- **Why random `Effect Hit@10` (`89.60%`) exceeds neural models (`71.2%–75.2%`):**
  Sampling 10 random clips across 5 balanced effects yields `1 − (4/5)^10 = 89.3%`
  chance of hitting any clip with that effect regardless of instrument, whereas
  neural retrievers cluster top-10 results tightly around the queried instrument
  and dry profile. Evaluating effect recognition at `k = 1` (`44.80%` CLAP vs.
  `16.80%` random) or via matched-profile `Effect-only AP` (`62.11%` vs.
  `39.17%`) removes that coarse-attribute inflation.

## Key observations and cross-study context

1. **Controlled effect discrimination:** When the underlying dry stem is held
   strictly identical, CLAP achieves `62.11%` effect-only AP (`48.80%` 5-way
   same-seed win rate), driven by strong sensitivity to time-based effects
   (`hall_reverb` `92.13%` EffAP, `delay` `86.17%` EffAP) and moderate
   sensitivity to `overdrive` (`55.60%`). By contrast, MuQ-MuLan Large
   (`41.54%` EffAP, `21.60%` 5-way) and CLaMP 3 SAAS (`43.89%` EffAP, `25.60%`
   5-way) sit close to seeded random (`39.17%` EffAP, `21.20%` 5-way) on
   effect-only discrimination, echoing CLAP's effect-retrieval lead in
   [RM-006](2026-11-19-rm006-instrument-effect-retrieval.md) (`33.46%` vs
   `26.47%` / `29.18%` within-instrument AP) with a strictly controlled
   dry-stem design.
2. **Hard effects:** Neither `low_pass` nor `dry` (explicit absence of effect)
   is reliably separated above chance by any of the three models under exact
   dry-stem control.
3. **Loops vs. one-shots:** MuQ-MuLan Large matches or edges out CLAP in
   full-catalog `Hit@10` on loops (`68%` vs `60%` percussion loops, `65%` vs
   `60%` synth bass loops, `45%` vs `35%` synth pluck loops), but both
   MuQ-MuLan Large and CLaMP 3 SAAS collapse on isolated one-shots (`0%`–`25%`
   `Hit@10`), whereas CLAP reaches `90%` `Hit@10` on percussion one-shots and
   `60%` on synth bass one-shots.

## Limits

These results measure recipe-defined relevance on CPU-synthesized audio.
Perceived musical realism remains unmeasured, and cross-study comparisons with
[RM-005](2026-11-18-rm005-expanded-retrieval.md) and
[RM-006](2026-11-19-rm006-instrument-effect-retrieval.md) must keep their
different catalogs, durations, query formats, and label sources in view.
