# FSLD download and integrity checks

## State

Recorded download/integrity observations from 2026-11-05. Not an annotation audit
or a retrieval-quality experiment. Commands, counts and prior test outcomes below
are carried forward from the original run; this documentation migration did not
repeat the downloads, integrity checks, or implementation tests.

## Updated

2026-11-05 (navigation and state labels).

## Related records

[Experiment index](index.md), [FSLD specification](../datasets/fsld.md), and
[TASK-001](../tasks/TASK-001-catalog-audit.md).

## Reproducibility context

Code revision, exact dependency versions and machine details were not recorded
in the original note: TODO recover these before treating the commands as a fully
frozen reproduction environment. The observations remain evidence of that run.

## Source and configuration

- Date: 2026-11-05.
- Source: [Zenodo record 3967852](https://zenodo.org/records/3967852).
- Proxy: quota 100 for each of bass, drums, keys, and lead; seed 42;
  six concurrent download workers (script default).
- Full: all 9,486 WAV members identified in the archive, extracted to
  `data/raw/fsld/full/audio/`; original archive retained.
- Local files and catalogs are ignored by Git. An editable project installation
  and development dependencies are installed in `.venv` using Python 3.12.14.

## Commands

Run from the repository root:

```bash
uv --cache-dir /tmp/musa-uv-cache venv --python python3 .venv
uv pip install --cache-dir /tmp/musa-uv-cache --python .venv/bin/python -e '.[dev]'
.venv/bin/python scripts/download_proxy_dataset.py --quota-per-role 100 --seed 42
.venv/bin/python scripts/download_full_dataset.py --extract
curl --fail --location --retry 3 --max-time 60 \
  https://zenodo.org/api/records/3967852 \
  --output data/raw/fsld/zenodo_record_3967852.json
.venv/bin/python scripts/verify_fsld_datasets.py
.venv/bin/python -m pytest tests -q
```

The full download CLI expects shared metadata and annotations prepared by the
proxy pipeline. Run the proxy command first on a fresh checkout. Interrupted
full downloads resume from `FSL10K.zip.part` with the same command.

## Verification

Zenodo's record reports:

| Archive | Bytes | Published MD5 |
| --- | ---: | --- |
| `annotations.zip` | 1,564,890 | `3920ee437802cf047a990b2968fa066c` |
| `FSL10K.zip` | 8,841,802,341 | `c260a1203a82c1dda80ec1de75e5e23f` |

`scripts/verify_fsld_datasets.py` compares both archives to these source checksums
using the locally saved Zenodo API response. It checks catalog counts, CSV versus
Parquet identifiers/paths/roles, all catalog paths, proxy balance and SHA-256
identifiers, full extracted file sizes and ZIP CRCs, and byte equality between
each proxy loop and the corresponding full loop. It writes measured sizes and
verification time to `data/processed/fsld_download_verification.json`.

## Results and limits

- Proxy download completed: 400 WAV files, 449,745,014 audio bytes,
  exactly 100 loops per requested role.
- Both archive checksums match the published MD5 values.
- Full download and extraction completed: 9,486 WAV files,
  11,022,096,148 extracted audio bytes; the 8,841,802,341-byte archive is retained.
- Final verifier passed all checks: CSV/Parquet catalog consistency, all local
  audio paths, all full audio sizes/CRCs, all proxy SHA-256 identifiers, balanced
  roles, and byte equality of all 400 proxy/full pairs. The report is saved at
  `data/processed/fsld_download_verification.json`.
- Existing implementation checks: 6 passed.
- Integrity checks establish download/extraction consistency. They do not
  validate the musical annotations or role assignments. Full catalog IDs retain
  the existing `fsld_full_<sound_id>` convention; only proxy catalog IDs are
  audio SHA-256 hashes.
