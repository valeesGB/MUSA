# FSLD catalog and annotation audit

## State

Recorded observations, audit/policy v1. Automatic annotation agreement checks;
no independent assessment of musical correctness or stylistic relevance.

## Updated

2026-11-05.

## Related records

[Experiment index](index.md), [TASK-001](../tasks/TASK-001-catalog-audit.md),
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md),
[dataset guidance](../datasets/fsld.md), [source summary](../literature/fsld-2020.md),
[decisions](../decisions.md#fsld-audit-and-corrections).

## Question and reproducibility context

Can the existing proxy/full catalog identities and labels be traced without
changing original data or silently promoting inferred labels to evaluation truth?

- Revision: `c9ff36069cb97c029b2a8585d6ab1d2c8d123e38` plus the dirty working tree
  implementing this audit. `input_manifest.json` records Git status and SHA-256
  fingerprints of the actual audit, ingestion, schema, configuration and CLI sources.
- Audit schema `1.0.0`; eligibility policy `fsld-conservative-1`. No seed or GPU.
- Python 3.12.14; musa 0.1.0, pandas 3.1.1, pyarrow 26.0.1, pydantic 2.14.3.
- Inputs: both CSV/Parquet pairs under `data/processed/`, shared metadata,
  archived/extracted annotations and full audio ZIP under `data/raw/fsld/`, and
  both local audio trees. Every consumed file has size and SHA-256 in the manifest;
  each unique audio path is hashed once per run, in streaming chunks.
- Source versions: Zenodo record 3967852, version 1.0; saved download provenance
  is in the [integrity record](2026-11-05-fsld-download.md). This audit performs no
  network calls and does not repeat decoded-audio or ZIP CRC validation.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `annotations.zip` | 1,564,890 | `e062f1f8e298730df92a879c302ce2c4f718039a3979442abc8aaca1258ac38e` |
| `full/FSL10K.zip` | 8,841,802,341 | `c74f3c5e5535241b20cc5c3f9ba4764c7508afbdf1436f9b9eb00ea134524ddf` |
| `metadata.json` | 10,494,557 | `c97b51b7e827c002d2535e572f4bf6b6289d6edce390ea5a673c02045e213bce` |

## Commands

From the repository root:

```bash
.venv/bin/python -m pytest tests -q
.venv/bin/python scripts/audit_fsld_catalogs.py --root . --output-dir data/processed/fsld_audit
.venv/bin/python scripts/audit_fsld_catalogs.py --root . --output-dir data/processed/fsld_audit_repeat
```

Compare all bundle files except `run.json` (isolated timestamps, root and output
location), using this command; do not compare only counts:

```bash
.venv/bin/python - <<'PYCOMPARE'
from pathlib import Path
from hashlib import sha256
a, b = (Path('data/processed') / name for name in
        ('fsld_audit', 'fsld_audit_repeat'))
assert {p.name for p in a.iterdir()} == {p.name for p in b.iterdir()}
files = sorted(p.name for p in a.iterdir() if p.name != 'run.json')
assert all(sha256((a/name).read_bytes()).digest() ==
           sha256((b/name).read_bytes()).digest() for name in files)
print(f'{len(files)} comparable artifacts identical')
PYCOMPARE
```
Original input hashes in both manifests also establish that originals were preserved.

## Outputs and observations

The ignored `data/processed/fsld_audit/` bundle contains `summary.json`,
`input_manifest.json`, structured `exceptions.json`, `audio_archive_members.json`,
`identity_crosswalk.parquet`, `raw_annotations.parquet`, `field_provenance.parquet`,
`field_eligibility.parquet`, `field_changes.json`/`.parquet`, four separate corrected
catalog exports, and `run.json`. Corrected exports preserve original order, IDs,
paths and all fields except `key_gt`; both original representations are retained.

| Observation | Proxy | Full |
| --- | ---: | ---: |
| Catalog rows / unique source IDs / local WAV files | 400 | 9,486 |
| Metadata coverage | 400 | 9,486 |
| Human annotation coverage | 400 | 2,936 |
| No human annotation | 0 | 6,550 |
| Annotation-mapped role | 400 | 2,858 |
| Keyword-inferred role | 0 | 5,276 |
| Fallback role | 0 | 1,352 |
| Unexplained role | 0 | 0 |
| Missing catalog BPM | 0 | 6,554 |
| Nonfinite catalog BPM | 0 | 0 |
| Missing key, original → corrected | 98 → 143 | 7,759 → 8,088 |
| Key formatting corrections | 206 | 1,132 |
| Minor formatting / invalid-pair removal | 161 / 45 | 803 / 329 |
| Eligible role | 343 | 1,105 |
| Eligible BPM | 366 | 1,816 |
| Eligible key (corrected catalog) | 227 | 736 |

There are 9,493 metadata IDs, seven without distributed audio (listed in summary),
9,486 WAV archive members with distinct source IDs, and 4,420 annotation files
covering 2,936 sounds. Extracted annotations match archive members byte for byte.
CSV/Parquet comparisons cover every cell and column order; no differences found.
Full annotation counts: 6,550 with none, 1,464 with one, 1,462 with two, eight with
three, two with four. Proxy: 290 with one, 110 with two. Counts are retained in the
eligibility tables; single-annotator cases are not independent consensus evidence.

All 400 shared source IDs have matching proxy/full audio hashes and IDs consistent
with each catalog's existing convention. Ten original role labels differ because
proxy selection and full instrument priority differ; BPM and key labels match.
There are 407 duplicate-byte groups: 400 proxy/full shared-source pairs and seven
additional pairs of distinct full-library source IDs. No within-proxy duplicate
bytes; seven within-full duplicate groups. The crosswalk retains all members for
later split design; byte equality is not perceptual duplicate detection.

| Consolidation diagnostic (catalog sounds) | Proxy | Full |
| --- | ---: | ---: |
| Any defined-tempo flag but not all | 24 | 324 |
| At least one tied active instrument vote | 32 | 869 |
| Even positive-BPM count uses upper middle | 107 | 1,413 |
| First tonic/mode originate in different records | 1 | 23 |
| Key or mode input-order sensitivity | 19 | 214 |
| Multiple consolidated instruments | 51 | 1,324 |
| Invalid/missing raw BPM records | 3 | 59 |
| Invalid/missing raw tonic/mode pairs | 200 | 2,553 |

These describe existing aggregation, not newly adopted consensus rules. The
loader docstring now describes its actual behavior. No voting, BPM, role-priority,
key/mode selection or sample membership rule changed. Directory/ZIP input order
is captured in the raw table because existing first-value selection depends on it.

## Eligibility and limitations

Policy v1 requires available nonempty audio, traceable identity, annotations,
no discard and no explicit poorly-cut flag. Role needs complete, identical flags,
one active instrument and a supported matching mapping. Completeness concerns the
six roles documented by the source; absent optional `other` is retained as absent.
Five records contain text-valued `other`; replay preserves their truthiness, while
role eligibility excludes these nonboolean cases. Other missing source flags are
also excluded. Chords→keys remains a broad mapping, not a claim about a piano.

BPM needs every record to declare defined tempo and the same finite positive
numeric value (comma decimal parsing, no tolerance). Key needs every record's own
valid normalized tonic/mode pair to match; independently selected mixed pairs
cannot qualify. Eligible values must match the corrected catalog. Inference,
fallback, ties, multiple instruments, incomplete pairs and conflicting values have
field-specific exclusions in the tables. Missing well-cut/discard fields do not
invent explicit negative judgments. This policy supports annotation-based checks;
it cannot validate musical correctness or stylistic relevance.

The historical 9,455 is traceable to the published Zenodo description and paper;
the discrepancy of 31 relative to archive members remains **unresolved**. The
paper also describes an initial pool of 9,490; none of these source counts explains
the local archive/metadata difference. No records are removed to force agreement.

## Acceptance and verification evidence

- Both catalogs/counts: the table above and `summary.catalogs`/`summary.sources`.
- Duplicate/identity consistency: `identity_crosswalk`, duplicate groups and
  `summary.proxy_full_overlap`, including the ten role discrepancies.
- Missing fields/role origins: coverage table, role origins, per-field provenance.
- Consolidation discrepancies: diagnostic table, corrected formatting exports and
  explicit eligibility exclusions; scientific uncertainty remains documented.
- Traceability/subsets: manifest, raw member/annotator source IDs, vote counts,
  original/corrected values and versioned eligibility. No personal identities inferred.
- Verification: **35 tests passed** (six original plus audit fixtures); local audit
  exits `0` with zero structural failures. Repeat verification: both full local runs exited `0`; all **14 comparable
  artifacts are byte-identical**, including input manifests, corrected catalogs
  and Parquet tables. Only `run.json` is excluded. Summary SHA-256:
  `93241b8b4fe9bbfefe6f3e6f62c2203437e926b189d91a6dc79af7aece9f0777`.
  Strict JSON parsing passed; crosswalk has 9,886 rows and eligibility has 29,658
  rows. Readback verified both corrected formats preserve all unrelated fields.
  Local Markdown targets resolve and `git diff --check` passes.

Tests cover missing/malformed inputs, missing columns, archive/extraction mismatch,
all-field CSV/Parquet comparison, duplicate bytes, invalid IDs, empty/missing audio,
proxy/full hash disagreement, inferred/fallback roles, incomplete/text flags,
ties/multiple instruments, conflicting/nonfinite BPM, mixed-source key/mode,
order sensitivity, strict mode aliases and unknown modes, unchanged originals and
unrelated export fields, strict JSON, failure reports and CLI exit `2`.
Initial GitHub CLI readback verified [issue #2](https://github.com/valeesGB/MUSA/issues/2)
is `CLOSED` / `COMPLETED`, with six checked criteria and the exact saved evidence
body. The body includes measured results and commands because new repository
file links need commit/push. Connector access returned 404; the CLI succeeded.

No LaTeX changed; no thesis build was required. Local reports must be preserved or regenerated. See the publication record below
for the subsequent commit/push and review state.

## Pull request publication

The audit implementation and supporting records were committed as `0edcb12`
and pushed on `issue-2-fsld-catalog-audit`. [PR #14](https://github.com/valeesGB/MUSA/pull/14)
is open against `main`, with `Closes #2`. At the user's request, issue #2 was
reopened for review and will close on merge; no merge was requested. This
supersedes the initial manual issue closure above. The measurements and input
manifest still describe the earlier audit run; publishing does not change those
recorded input versions or claim a new measurement. The 35 tests passed again
before publication; the report bundles remain ignored local artifacts.

## Review state update — 2026-11-05

[PR #14](https://github.com/valeesGB/MUSA/pull/14) merged into `main` on
2026-11-05 (verified with `gh pr view 14 --json state,mergedAt`). Issue #2 is
closed by the merge. Earlier open/reopened publication wording describes the
historical review state. TASK-003 dependency is satisfied.
