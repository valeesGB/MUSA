# Independent instrument-classifier feasibility

## State

Recorded observations. TASK-027 complete via the explicit **no-go** path:
no instrument target is eligible for production screening from this evidence.
This is not a general claim that these classifiers are unusable.

Reassessment (2026-11-08): the adoption decision means **not yet validated**,
not classifier incapability. IRMAS could not meet the required six-target coverage
regardless of model performance. All v1 held-out data is now inspected. Follow the
[separate v2 assessment](2026-11-08-classifier-presence-feasibility.md); the original
artifact bundle and measured results below are unchanged.

## Updated

2026-11-07.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[Essentia survey](../literature/essentia-instrument-tagging.md),
[PANNs survey](../literature/panns-instrument-tagging.md),
[IRMAS source](../literature/irmas-reference.md),
[reference specification](../datasets/irmas-feasibility.md),
[artifact inventory and six-target mapping](../../benchmarks/classifier-feasibility-v1/README.md).

## Question and reproducibility context

Can the proposed six-instrument screen be justified by independent reference audio?
User execution request: issue #57, 2026-11-07. Branch starts at main `7f761fb`;
protocol committed at `a2b7386` before preparation/inference. The runner's preparation
filter was subsequently corrected to exclude README text without a matching WAV;
no protocol, threshold rule or selection seed changed after predictions.
Later changes add metric replay validation/report rendering without changing inference.

Use the isolated Python 3.12.14 Linux x86-64 environment in
[requirements/screening.lock](../../requirements/screening.lock).
Essentia-TensorFlow 2.1b6.dev1389; panns-inference 0.1.1; torch 2.5.1;
librosa 0.11.0; numpy 1.26.4. CPU: Xeon W-2225, 4 cores/8 threads;
four inference threads. Environment, versions and hashes:
[run.json](../../benchmarks/classifier-feasibility-v1/run.json).

Essentia uses 16 kHz MonoLoader, quality 4; Discogs `PartitionedCall:1` embeddings,
40-class `model/Sigmoid` head, mean over patches, repeated final patch, native
64-patch batch behavior. PANNs uses native Cnn14 527-class clip scores, whole-clip
32 kHz mono soxr_hq loading, no repeated padding. Both are evaluation-only on CPU.
A preliminary Essentia import could not load CUDA 11 libraries; the recorded run
explicitly hides GPUs. No system CUDA changes were made.

## Commands

From the repository root (network downloads; original audio/weights are ignored):

```sh
uv venv --python 3.12 .venv-screening
uv pip sync --python .venv-screening/bin/python requirements/screening.lock
mkdir -p data/models/screening data/raw/classifier-feasibility
curl -L --fail -o data/models/screening/discogs.pb https://essentia.upf.edu/models/music-style-classification/discogs-effnet/discogs-effnet-bs64-1.pb
curl -L --fail -o data/models/screening/discogs.json https://essentia.upf.edu/models/music-style-classification/discogs-effnet/discogs-effnet-bs64-1.json
curl -L --fail -o data/models/screening/instrument.pb https://essentia.upf.edu/models/classification-heads/mtg_jamendo_instrument/mtg_jamendo_instrument-discogs-effnet-1.pb
curl -L --fail -o data/models/screening/instrument.json https://essentia.upf.edu/models/classification-heads/mtg_jamendo_instrument/mtg_jamendo_instrument-discogs-effnet-1.json
curl -L --fail -o data/models/screening/Cnn14.pth 'https://zenodo.org/records/3987831/files/Cnn14_mAP=0.431.pth?download=1'
curl -L --fail -o data/models/screening/classes.csv https://storage.googleapis.com/us_audioset/youtube_corpus/v1/csv/class_labels_indices.csv
curl -L --fail -o data/raw/classifier-feasibility/IRMAS-TestingData-Part1.zip https://zenodo.org/records/1290750/files/IRMAS-TestingData-Part1.zip
sha256sum --check benchmarks/classifier-feasibility-v1/models.sha256
# Upstream panns-inference imports this fixed cache path and otherwise calls wget.
mkdir -p ~/panns_data
# Copy only if absent; if present, first verify it matches classes.csv.
cp -n data/models/screening/classes.csv ~/panns_data/class_labels_indices.csv
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_classifiers.py prepare
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_classifiers.py essentia
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_classifiers.py panns
uv run --no-sync python scripts/validate_instrument_classifiers.py summarize
uv run --no-sync pytest tests -q
```

`prepare` fetches only selected TrainingData members via HTTP Range. It verifies
Part1's full published MD5 and selected members' CRCs, preserves source files and
writes both inventories before inference. The published manifests, rather than a
future server's state, define the recorded subset. Inference verifies source SHA-256.
To retain published evidence, replay in another checkout or copy artifacts first:
preparation/inference overwrite their outputs; this diagnostic runner is not the
resumable production pipeline planned in TASK-031. Metric replay alone needs no
model environment, audio or network. Model/hash download errors must be resolved,
not silently replaced. No raw audio/weights are distributed in the PR.

## Outputs and observations

- Development: 55 clips, five positives per reference class, 165.0 seconds total,
  approximately three seconds each. Held-out: 31 distinct song stems, 506.7 seconds,
  six to twenty seconds each, from official TestingData Part1 only.
- Held-out positive counts: cel 2, cla 1, flu 3, gac 6, gel 11, org 5, pia 11,
  sax 6, tru 5, vio 4, voi 8. Five-positive quotas are unmet for five classes;
  no new archive/class substituted to improve this result.
- Both models retain all 86 predictions and full ordered score vectors, with
  **86/86 successful inference** for each and zero source-byte duplicates across
  development/held-out. No classifier-score-dependent selection or generator labels.
- [Per-class results](../../benchmarks/classifier-feasibility-v1/metrics.md) provide
  separate development/held-out precision, recall and predicted coverage;
  [summary.json](../../benchmarks/classifier-feasibility-v1/summary.json) adds TP/FP/FN,
  positive counts, failure counts and exact fractions. Undefined precision stays null.
  Thresholds maximize development F1 on the predeclared grid, ties choosing higher
  thresholds. Held-out scores/labels never select thresholds.
- Both models predict no held-out piano or organ positives at their selected
  thresholds (recall 0/11 and 0/5). Other classes vary; e.g. PANNs trumpet P/R is
  5/6 and 5/5, but electric-guitar recall is 2/11. These are annotation comparisons,
  not acoustic-absence or generalization guarantees.
- Essentia emitted repeated native “No network created” warnings despite returning
  finite valid vectors. The complete raw log remains in ignored
  `data/raw/classifier-feasibility/essentia.log`; its hash is recorded in run.json.
  These warnings are disclosed, not reclassified as failed predictions.

Single sequential CPU pass per model (decode/resample included in per-clip timing;
ledger serialization excluded; initialization separate; no controlled speed claim):

| Model | Initialization (s) | Development total / median clip (s) | Held-out total / median clip (s) |
| --- | --- | --- | --- |
| Essentia | 0.817 | 50.197 / 0.908 | 28.400 / 0.917 |
| PANNs Cnn14 | 15.178 | 5.176 / 0.067 | 7.182 / 0.265 |

First-use costs are retained. Clip lengths and preprocessing differ; these figures
are not an apples-to-apples architecture benchmark or GPU throughput estimate.

## Interpretation, decision and next gate

**No-go for the proposed six-target automatic screen; eligible targets: none.**
The bounded sample has little per-class support and a development/test duration and
annotation-density shift. IRMAS labels predominantly pitched instruments rather than
complete presence/absence; its main taxonomy omits bass, drums and synthesizer.
Cello/violin cannot stand in for string sections, nor can classifier agreement
establish truth. Human references are independent of generator prompts, but overlap
with each pretrained model's upstream training collection has not been exhaustively
audited. Do not call this a model-training-independent benchmark.

Neither good individual precision nor the observed failures justify production
thresholds. TASK-028 may document a revised feasibility plan or an explicit stop;
it must not freeze six-target screening as validated. To reconsider: obtain licensed,
independently labeled references covering all six targets, including relevant
negative/co-occurrence cases and short generated-like clips; audit recording/training
provenance; predeclare sufficient support and acceptance thresholds; then run a new
version with development-only threshold fitting and untouched held-out assessment.
Keep these negative findings and the original matrix; no pilot or retrieval run is
started here. Weight-deployment licensing remains unresolved for PANNs as recorded
in its survey. Existing FSLD results, retrieval defaults and judge gates are unchanged.

## Verification

Metric replay is deterministic from committed ledgers, rejects altered manifests,
protocols, missing/duplicate records, invalid vectors and cross-split byte duplicates.
Targeted tests also check failure denominators and held-out threshold isolation.
Final check counts and PR state are recorded in TASK-027 and project status.
