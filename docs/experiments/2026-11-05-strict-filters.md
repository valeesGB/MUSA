# Strict filter verification

## State

Recorded observations; TASK-007 implementation acceptance complete.
[PR #18](https://github.com/valeesGB/MUSA/pull/18) is open, unmerged.

## Updated

2026-11-05.

## Related records

[TASK-007](../tasks/TASK-007-strict-filters.md), [contracts](../design/retrieval-contracts-v1.md),
[acoustic evidence](2026-11-05-acoustic-descriptors.md), [index](index.md).

## Question and reproducibility context

Verify strict candidate eligibility, provenance and complete diagnostics without
relaxing constraints. Revision: base `259e46c` plus TASK-007 working-tree changes.
Python 3.12.14, shared general project environment. No random seed or model needed.
Inputs: existing `data/processed/retrieval_contracts` sample artifact,
`fsld_audit` fingerprints and `acoustic_descriptors/proxy-run-1` descriptor artifact.
The smoke utility validates both manifests and ordered sample/hash alignment before
filtering. Source data and derived inputs were read only; no outputs were persisted.

## Commands

From `/tmp/musa-issue-7`:

```sh
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python -m pytest tests/test_filters.py -q
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 /home/giacolees/Projects/musa/.venv/bin/python -m pytest -q
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python scripts/validate_strict_filters.py --data-root /home/giacolees/Projects/musa/data/processed
git diff --check
```

## Outputs and observations

20 focused tests and all 147 suite tests passed. The existing ten-sample acoustic
fixture emits its expected FFT length warning. Tests cover inclusive tempo/acoustic
endpoints and just-outside values, zero bounds, unrestricted RMS, exact normalized
keys without enharmonic expansion, catalog role disagreements, missing/failed
measurements, annotated precedence regardless of eligibility, half/double disabled
and enabled, native multiplier preference, invalid domains/numeric types, identity
and hash errors, empty universes, deterministic sorting and no top_k truncation.

Read-only proxy smoke observations (400 candidates each): unconstrained text retains
400, bass retains 100, bass + 120 BPM ±4% + LFER [0,1] retains 26, centroid ≥1e9 Hz
retains zero. Combined-query independent counts are role 100/300/0, BPM 95/305/0,
LFER 400/0/0 (passed/failed/missing). Impossible centroid counts are 0/400/0.
Reversing sample and descriptor input order produces identical complete outcomes.
`git diff --check` passed. No LaTeX edits; no thesis build required.

## Interpretation and limits

These establish constraint implementation and artifact compatibility, not musical
annotation correctness, tempo accuracy, relevance or retrieval performance. Text
and top_k are left for ranking/engine integration; filter-only output contains all
eligible candidates and explicit rejected-row observations. Full-library descriptor
extraction and evaluation remain later tasks.
