# Research Source Code: `musa`

This directory houses the core reusable research modules and data engineering pipelines for the MUSA (Multimodal Understanding and Sound Arrangement) framework.

## Package Structure

```text
src/musa/
├── __init__.py
├── core/
│   ├── __init__.py
│   ├── config.py         # Path management, Zenodo settings, and sampling defaults
│   └── logging.py        # Centralized ISO-timestamped logging
└── data/
    ├── __init__.py
    ├── catalog.py        # SHA-256 hash computation, catalog construction, Parquet/CSV export
    ├── fsld_loader.py    # Consensus parser for annotations.zip and metadata.json
    ├── pipeline.py       # End-to-end download, selective ZIP extraction, and indexing orchestrator
    ├── sampler.py        # Deterministic stratified sampler balancing musical roles
    ├── schemas.py        # Pydantic schemas strictly matching docs/experiments/datasets.md
    └── zenodo_client.py  # HTTP Range requests, remote ZIP directory parser, and retry backoff
```

## Setup

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e .
```
