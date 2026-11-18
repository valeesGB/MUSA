# RM-005 retrieval alternatives

## State

Recorded follow-up to [TASK-050](../tasks/TASK-050-single-instrument-retrieval.md)
under [TASK-051](../tasks/TASK-051-rm005-retrieval-alternatives.md).

## Updated

2026-11-18.

## Inputs and methods

Use the frozen [protocol](../evaluation/single-instrument-protocol-v1.md), all
64 held-out clips and all 12 original query strings. The base revision is
`321e3825aecce74ebbc6bee76b9d94cd8766c2b4` (the integration head of PR #113).
The local audio files were verified against the WAV and decoded PCM hashes.
Development smoke tests used the first usable development clip per target in
ledger order. Each ran the complete score path on four clips before scoring
the held-out audio. Prompt intent was joined by candidate and query IDs for
metric calculation.

- **MuQ-MuLan Large** encodes mono audio resampled to 24 kHz and the original
  English queries. Rankings use cosine similarity of the global embeddings.
  [Official checkpoint](https://huggingface.co/OpenMuQ/MuQ-MuLan-large)
- **CLaMP 3 SAAS** uses the authors’ MERT-v1-95M preprocessing with 24 kHz mono
  audio, normalized processor input, five-second windows, and mean pooling
  across each window’s frames. The authors’ CLaMP extractor uses the complete
  SAAS state, global audio and text embeddings, and the original query strings.
  Rankings use cosine similarity. The adapter translates the two legacy MERT
  positional convolution weight-normalization keys to the current PyTorch
  names and loads the state strictly. The initial run warned that the two
  tensors were newly initialized. Only the corrected rerun is published.
  [Official CLaMP 3 implementation](https://github.com/sanderwood/clamp3)
- **PANNs Cnn14** uses the raw clipwise AudioSet outputs from mono audio
  resampled to 32 kHz. Query IDs select Piano (153), Drum kit (162), Bass
  guitar (142), or Acoustic guitar (143). Drum kit and Bass guitar cover
  broader categories than the acoustic drum kit and electric bass targets.
  Each class has exactly one ranking repeated across its three query IDs.
  [Official PANNs implementation](https://github.com/qiuqiangkong/audioset_tagging_cnn)

Scores are sorted descending with ascending candidate ID breaking ties. Full
average precision (AP) is the sum of precision at each relevant rank divided
by the number of relevant clips. All 16 prompt-derived positives per class
are present, so recall@5 is capped at 31.25%. Metrics average the three
queries per class, then average the four classes. Paired differences
subtract CLAP on the identical query and follow the same aggregation. The
exact prompt metadata and seeded random references retain their saved orders.

## Reproduction

Use Python 3.12 and the per-model [runtime locks and asset pins](../../requirements/rm005/).
GPU inference was local on one RTX A6000 (driver 615.78.08), with offline
model loading, FP32, deterministic algorithms and TF32 disabled. Stage
each Hugging Face file from its pinned revision in the corresponding
`data/models/rm005/<directory>/` path from `models.json`. Check out the
pinned upstream MuQ and CLaMP 3 revisions in `muq/` and `clamp3/`.
Stage the local Cnn14 checkpoint and label CSV in `panns/` under their
manifest filenames. PANNs additionally reads the identical label CSV at
its upstream default `~/panns_data/class_labels_indices.csv`.

Run from the repository root, one model at a time.

```sh
for model in panns mulan clamp3; do
  runtime=".venv-rm005-$model"
  uv venv --python 3.12 "$runtime"
  uv pip sync --python "$runtime/bin/python" "requirements/rm005/$model.lock"
  uv pip install --python "$runtime/bin/python" --no-deps -e .
  CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
    CUBLAS_WORKSPACE_CONFIG=:4096:8 UV_PROJECT_ENVIRONMENT="$runtime" \
    timeout 2h uv run --no-sync python -m scripts.evaluate_instrument_alternatives \
    data/generated/single-instrument-v1 data/processed/rm005-alternatives --run "$model"
done
uv run --no-sync python -m scripts.evaluate_instrument_alternatives \
  docs/experiments/artifacts/single-instrument-v1 data/processed/rm005-alternatives --write-report
```

The [published evidence](artifacts/rm005-retrieval-alternatives/) records the
full rankings, smoke candidate receipts, runtimes and per-query, per-class and
macro metrics. It references the [original baseline bundle](artifacts/single-instrument-v1/)
for CLAP, metadata and random rankings.

```sh
sha256sum -c docs/experiments/artifacts/single-instrument-v1/SHA256SUMS
sha256sum -c docs/experiments/artifacts/rm005-retrieval-alternatives/SHA256SUMS
uv run --no-sync python -m scripts.evaluate_instrument_alternatives \
  docs/experiments/artifacts/single-instrument-v1 docs/experiments/artifacts/rm005-retrieval-alternatives
uv run pytest
```

## Observations

All three alternatives passed the development smoke test and produced
12 rankings of 64 hash-matched candidates. Wall times for asset checks,
model loading, smoke testing and held-out inference were 24.94 s for PANNs,
42.88 s for MuQ-MuLan and 20.38 s for CLaMP 3. PANNs produced identical
score and candidate sequences across each tag's three query IDs. A second
corrected CLaMP 3 run reproduced every saved score and rank.

| System | Macro precision@5 | Macro recall@5 | Macro AP | Paired AP change vs CLAP |
| --- | ---: | ---: | ---: | ---: |
| CLAP | 95.00% | 29.69% | 91.19% | — |
| MuQ-MuLan Large | 93.33% | 29.17% | 89.94% | −1.26 pp |
| CLaMP 3 SAAS | 98.33% | 30.73% | 83.65% | −7.54 pp |
| PANNs Cnn14 (fixed vocabulary) | 100.00% | 31.25% | 99.49% | +8.30 pp |
| Exact prompt metadata | 100.00% | 31.25% | 100.00% | +8.81 pp |
| Seeded random | 31.67% | 9.90% | 31.59% | −59.60 pp |

### Acoustic drum kit

| System | Precision@5 | Recall@5 | AP | Paired AP change vs CLAP |
| --- | ---: | ---: | ---: | ---: |
| CLAP | 80.00% | 25.00% | 69.93% | — |
| MuQ-MuLan Large | 100.00% | 31.25% | 82.36% | +12.43 pp |
| CLaMP 3 SAAS | 100.00% | 31.25% | 58.57% | −11.36 pp |
| PANNs Cnn14 (Drum kit) | 100.00% | 31.25% | 100.00% | +30.07 pp |
| Exact prompt metadata | 100.00% | 31.25% | 100.00% | +30.07 pp |
| Seeded random | 53.33% | 16.67% | 35.18% | −34.75 pp |

## Interpretation and limits

CLaMP 3 had the highest free-text precision@5, and CLAP had the highest
free-text macro AP. For acoustic drum kit, all alternatives filled the top
five with prompt matches for all three phrasings. MuQ-MuLan improved drum-kit
AP over CLAP. CLaMP 3 placed the remaining drum-target clips lower overall,
yielding lower AP despite its perfect top five.

PANNs ranked prompt-derived classes accurately with this hand-mapped
vocabulary. Its phrase-invariant scores cannot measure robustness to query
wording. All results describe retrieval against generation intent on this
pilot. Independent instrument judgments are unavailable.
