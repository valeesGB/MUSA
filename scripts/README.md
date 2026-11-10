# Scripts

Repeatable CLI commands, data ingestion pipelines, and experiment execution scripts.

## Ingestion & Dataset Preparation

### 1. Download Proxy Dataset (`FSLD`)

Downloads and indexes a balanced, stratified proxy subset of the Freesound Loop Dataset (FSLD, Zenodo record `3967852`) following the specifications in [docs/datasets/fsld.md](../docs/datasets/fsld.md).

```bash
python scripts/download_proxy_dataset.py --quota-per-role 100 --seed 42 --max-workers 6
```

Parameters:
* `--quota-per-role` (default: `100`): loops sampled per role (`bass`, `drums`, `keys`, `lead`), totaling 400 loops.
* `--seed` (default: `42`): random seed ensuring deterministic reproducibility.
* `--max-workers` (default: `6`): number of concurrent workers for HTTP Range audio downloads.
* `--force`: force re-download of existing raw files.

Output files:
* `data/raw/fsld/proxy/audio/*.wav`: 400 clean, single-role, well-cut 44.1 kHz `.wav` loops.
* `data/processed/fsld_proxy_catalog.parquet`: columnar catalog containing metadata and SHA-256 hashes.
* `data/processed/fsld_proxy_catalog.csv`: human-readable catalog table.

---

### 2. Download Full Dataset (`FSLD` / `FSL10K`)

Downloads the complete 8.84 GB `FSL10K.zip` archive with automatic resumption support, generates the 9,486-entry master catalog, and optionally extracts all audio files.

```bash
# Start background/interactive download with resume support
python scripts/download_full_dataset.py

# Download and extract all .wav files
python scripts/download_full_dataset.py --extract

# Rebuild only the full catalog from cached metadata
python scripts/download_full_dataset.py --build-catalog-only
```

Output files:
* `data/raw/fsld/full/FSL10K.zip`: complete Zenodo archive (8,841,802,341 bytes).
* `data/raw/fsld/full/audio/*.wav`: 9,486 unpacked loop files (when `--extract` is used).
* `data/processed/fsld_full_catalog.parquet`: 9,486-row master dataset catalog.
* `data/processed/fsld_full_catalog.csv`: human-readable full catalog.

## Acoustic descriptors

Install the `audio` extra, then run `python scripts/extract_acoustic_descriptors.py`
to extract the proxy from the validated sample artifact. See the
[baseline and full command](../docs/design/acoustic-descriptors-v1.md) for paths,
settings, failure handling and cache behavior.

## Dense embeddings

Use `scripts/extract_embeddings.py` in the pinned CLAP environment to extract or
resume a bundle, or pass `--verify-cpu` to check transferred query compatibility.
See [dense retrieval v1](../docs/design/dense-retrieval-v1.md) for commands and API.

## Reference inventory verification

`python -m scripts.verify_reference_inventory` checks the TASK-040 reference
inventory and resource estimates against local evidence and the existing release.
It is read-only by default and writes no receipt. To write the canonical full
receipt, pass explicit output paths:

```bash
python -m scripts.verify_reference_inventory \
  --full-release \
  --receipt docs/experiments/artifacts/reference-audit-v1/verification.json \
  --checksums docs/experiments/artifacts/reference-audit-v1/checksums.json
```

The receipt records the actual mode and command. See the
[reference inventory](../docs/evaluation/automatic-reference-inventory-v1.md)
and [audit experiment](../docs/experiments/2026-11-10-reference-audit.md).
