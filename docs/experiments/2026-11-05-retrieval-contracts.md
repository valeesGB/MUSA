# Retrieval contract verification

## State

Recorded observations for schema `1.0.0`; interface/integrity verification only.

## Updated

2026-11-05.

## Related records

[Experiment index](index.md), [TASK-003](../tasks/TASK-003-retrieval-contracts.md),
[contract specification](../design/retrieval-contracts-v1.md),
[audit inputs](2026-11-05-fsld-catalog-audit.md), [decisions](../decisions.md).

## Question and reproducibility context

Can queries/results round trip and portable artifacts reject invalid, unsafe or
misaligned inputs while preserving audited catalog identities and labels?

- Base revision `6827ccd` (merged audit PR #14), plus contract implementation on
  `issue-3-retrieval-contracts`. The delivered PR owns the exact code revision.
- Inputs: ignored local `data/processed/fsld_audit/` corrected proxy/full Parquet
  exports, identity crosswalk, field provenance and input manifest; original audio
  paths resolved under the repository root. Input fingerprints are exported in
  `samples.manifest.json`; audio hashes are retained per sample.
- Environment: Python 3.12.14, Pydantic 2.14.3, pandas 3.1.1, pyarrow 26.0.1,
  NumPy 2.5.4. No GPU, model, extraction, ranking or random seed.
- Configuration: canonical `fsld:<sound_id>`, adapter `audited-catalog-v1`,
  unchanged audio. No retrieval performance or musical correctness measurements.

## Commands

From the repository root:

```bash
.venv/bin/python -m pytest tests -q
.venv/bin/python scripts/validate_retrieval_contracts.py
git diff --check
```

The script verifies all catalog audio copies, writes a sample Parquet envelope,
JSON manifest, query/response/manifest JSON Schemas and `verification.json` under
ignored `data/processed/retrieval_contracts/`. It validates input/output fingerprints
and the entire exported sample table against its manifest and JSON round trip.

## Outputs and observations

- Full suite: **92 tests passed**, including 35 existing tests. Twelve JSON fixtures
  all validate or reject as intended and all valid fixtures round trip.
- Adapter: **9,486 canonical samples**, **400 proxy memberships**, **9,486 full
  memberships**, **400 shared sources**, **10 retained differing roles**.
- **7 duplicate-audio groups** retain separate canonical source IDs.
- **9,886 audio copies** hashed successfully against audited sample SHA-256.
- Exported sample table SHA-256:
  `537ee2b31174e593763ed5921b8c2470d98203eed1b0484bec222f595f45fe84`.
- Generated schemas and validated manifest/table round trips succeed.
- `git diff --check` passes. No LaTeX changed; no thesis build required.

Tests include query defaults, constraints without text, unknown fields, numeric
strings/booleans/nonfinite values, malformed keys, reversed/out-of-domain bounds,
inclusive tempo endpoints and half/double opt-in; result ranks, unique IDs, finite
and nullable scores, ordering, provenance and empty responses; changed file/input/
audio/config hashes, unsafe paths and symlink escape, duplicate/reordered/missing
IDs, nested table mismatches, wrong dimensions/dtypes, nonfinite matrices, missing
models and unaccounted/overlapping embedding failures. Synthetic audited catalogs
verify shared identity, distinct IDs with equal bytes, preserved differing labels,
and rejected label/identity/provenance/hash mismatches.

## Interpretation and limits

These checks establish interface consistency and byte integrity. Truthful producer
observations, annotation-based eligibility, independent musical validity and
perceived relevance remain distinct. This work implements no extraction, ranking,
retrieval CLI or performance evaluation. The adapter trusts the completed audit's
provenance and compares its values to corrected exports; local verification also
rehashes audio. The audit's missing-key `"nan"` representation is explicitly
handled only for matching null catalog values. Regeneration requires the local
ignored audit/audio inputs or rerunning the recorded audit.

## Delivery

Implementation commit `586df89` is published in [PR #15](https://github.com/valeesGB/MUSA/pull/15),
open against `main` with `Closes #3`. TASK-003 and project status record the same
review state. Issue #3 stays open until merge; no merge was performed.
