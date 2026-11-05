# Data Directory Layout

This directory stores datasets and processed catalogs for the MUSA project, organized to cleanly separate the rapid-prototyping **proxy dataset** (400 loops) from the **full production dataset** (9,486 loops).

All raw audio files and catalog binaries are excluded from version control (`.gitignore`).

## Directory Structure

```text
data/
├── raw/
│   └── fsld/
│       ├── annotations/             # Shared expert ground-truth annotations (JSON)
│       ├── metadata.json            # Master FSL10K metadata catalog (JSON)
│       ├── fsl10k_central_directory.bin # Cached ZIP64 central directory index
│       ├── proxy/
│       │   └── audio/               # 400 clean, single-instrument .wav loops (~430 MB)
│       └── full/
│           ├── FSL10K.zip           # Complete 8.84 GB raw Zenodo archive
│           └── audio/               # Full unpacked .wav collection (9,486 loops)
└── processed/
    ├── fsld_proxy_catalog.parquet   # Columnar proxy catalog (400 rows, pointing to proxy/audio/)
    ├── fsld_proxy_catalog.csv       # Human-readable proxy catalog
    ├── fsld_full_catalog.parquet    # Master full catalog (9,486 rows, pointing to full/audio/)
    └── fsld_full_catalog.csv        # Human-readable full catalog
```

## Dataset Commands

### 1. Proxy Dataset (400 loops, 100/role)
```bash
python scripts/download_proxy_dataset.py --quota-per-role 100 --seed 42
```

### 2. Full Dataset (9,486 loops, 8.84 GB)
```bash
# Download complete archive with automatic resume support
python scripts/download_full_dataset.py

# Download archive and unpack all audio loops into data/raw/fsld/full/audio/
python scripts/download_full_dataset.py --extract

# Rebuild only the master full catalog (Parquet + CSV)
python scripts/download_full_dataset.py --build-catalog-only
```

### 3. Verify Both Downloads

After downloading the proxy and extracting the full dataset, save the source
record and verify archive checksums, audio integrity, and catalog paths:

```bash
curl --fail --location --retry 3 https://zenodo.org/api/records/3967852 \
  --output data/raw/fsld/zenodo_record_3967852.json
python scripts/verify_fsld_datasets.py
```

The verifier writes `data/processed/fsld_download_verification.json`. Download
and verification notes are in the [dated download record](../docs/experiments/2026-11-05-fsld-download.md).
