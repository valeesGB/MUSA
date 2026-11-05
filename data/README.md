# Data Directory Layout

This directory stores datasets and processed catalogs for the MUSA project.
Raw audio files and generated catalog binaries are excluded from version control (`.gitignore`).

## Structure

```text
data/
├── raw/
│   └── fsld/
│       ├── annotations/       # Expert ground-truth annotations (JSON) from Zenodo (record 3967852)
│       ├── metadata.json      # Complete FSL10K metadata catalog from Zenodo
│       └── audio/             # Downloaded .wav loop samples (2-15s)
└── processed/
    ├── fsld_proxy_catalog.parquet  # Fast columnar catalog for MUSA multimodal retrieval
    └── fsld_proxy_catalog.csv      # Human-readable export of the proxy catalog
```

## Reproducibility

The proxy dataset can be downloaded and recreated deterministically at any time using:

```bash
python scripts/download_proxy_dataset.py --target-total 400 --seed 42
```
