# Scripts

Repeatable CLI commands, data ingestion pipelines, and experiment execution scripts.

## Ingestion & Dataset Preparation

### Download Proxy Dataset (`FSLD`)

Downloads and indexes a balanced, stratified proxy subset of the Freesound Loop Dataset (FSLD, Zenodo record `3967852`) following the specifications in [docs/experiments/datasets.md](file:///Users/valeriolisita/Projects/bsc-thesis/docs/experiments/datasets.md).

```bash
python scripts/download_proxy_dataset.py --quota-per-role 100 --seed 42 --max-workers 6
```

Parameters:
* `--quota-per-role` (default: `100`): loops sampled per role (`bass`, `drums`, `keys`, `lead`), totaling 400 loops.
* `--seed` (default: `42`): random seed ensuring deterministic reproducibility.
* `--max-workers` (default: `6`): number of concurrent workers for HTTP Range audio downloads.
* `--force`: force re-download of existing raw files.

Output files:
* `data/raw/fsld/audio/*.wav`: 400 clean, single-role, well-cut 44.1 kHz `.wav` loops.
* `data/processed/fsld_proxy_catalog.parquet`: columnar catalog containing metadata and SHA-256 hashes.
* `data/processed/fsld_proxy_catalog.csv`: human-readable catalog table.
