# TASK-001: Audit FSLD catalogs and annotation provenance

| Field | Value |
| --- | --- |
| ID | TASK-001 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#2](https://github.com/valeesGB/MUSA/issues/2) |
| Pull request | [#14](https://github.com/valeesGB/MUSA/pull/14) — open, awaiting review/merge |
| GitHub milestone | [RM-001 M1: Audit and contracts](https://github.com/valeesGB/MUSA/milestone/1) |
| GitHub labels | `roadmap:rm-001`, `area:data` |
| Dependencies | none |

## Objective

Produce the reproducible library audit required by RM-001 milestone 1, so that
retrieval filters and automatic evaluation distinguish annotations, inferred
labels, and missing or uncertain values. Query/result contracts are a separate
follow-up within that milestone.

## Prerequisites and constraints

- Use both local FSLD catalogs, shared metadata/annotations, and verified audio;
  see the [download notes](../experiments/2026-11-05-fsld-download.md).
- Preserve raw audio and annotations. Do not equate successful file verification
  with annotation correctness.
- Audit source behavior before changing consensus rules or regenerating catalogs.
  Document unsupported interpretations as TODO rather than inventing ground truth.

## Implementation steps

1. Inspect schemas, annotation consolidation, role mapping, sampling, and proxy/full
   catalog construction; trace each catalog label back to its source.
2. Add a repeatable audit command covering row counts, file resolution, hash/ID
   consistency, duplicate audio, proxy/full overlap, missing fields, role origin,
   and key formatting. Reuse existing download verification where appropriate.
3. Compare actual consolidation with documented rules, including tempo agreement,
   instrument voting, and key/mode selection; report disagreements and uncertainty.
4. Define how source IDs and per-field provenance are retained; document eligible
   evaluation subsets separately from the complete searchable library.
5. Resolve code/documentation discrepancies with evidence, adding focused behavior
   tests for any corrected implementation. Record durable choices in decisions.

## Deliverables

- Repeatable audit command and local machine-readable report.
- Concise experiment note with command, inputs, revision, counts, findings,
  limitations, and provenance/evaluation-subset policy.
- Necessary focused corrections and verification evidence, if discrepancies are found.

## Detailed resolution plan — 2026-11-05

Historical planning baseline (now implemented below): GitHub open issues were read through the CLI; #1 is the roadmap
tracker and #2 is the first actionable issue. That inspection supplied no acceptance evidence; execution evidence is recorded below.

### 1. Capture the baseline without regenerating catalogs

Implement reusable audit logic in `src/musa/data/audit.py` and a proposed
`scripts/audit_fsld_catalogs.py` entry point. Accept a project root and output
directory so synthetic fixtures and local datasets use the same implementation.
Record Git revision and dirty state, runtime/package versions, input hashes,
audit schema version and policy configuration. Read both CSV/Parquet pairs,
metadata, raw annotation records and archive member lists. Report parse failures
explicitly, rather than inheriting the loader's silent skip behavior.

Measure archive WAV members, unique source IDs, local files, catalog rows,
metadata IDs and annotated IDs separately. Compare their sets and list exceptions.
Investigate the historical 9,455 versus recorded 9,486 using source evidence;
if its origin cannot be established, retain an explicit unresolved TODO rather
than inventing a reason for the difference.

### 2. Establish identity and duplicate groups

Derive source sound IDs from current filenames and validate them against metadata,
annotations and archive membership. Produce a crosswalk containing catalog name,
existing `sample_id`, source sound ID, relative path and computed audio SHA-256.
Proxy IDs currently use SHA-256; full IDs use `fsld_full_<sound_id>`. Preserve
those existing IDs during the audit; propose migration separately for TASK-003.
Hash each unique path once, report duplicate-byte groups within each catalog and
across catalogs, and compare every proxy/full pair by source ID and hash. Report
conflicting fields across shared sounds. Byte hashes do not detect perceptual or
decoded-audio duplicates; state this limitation explicitly.

### 3. Trace labels and quantify consolidation behavior

Retain raw annotation file/member paths, annotator identifiers where present,
input hashes, values and vote counts in a provenance sidecar keyed by source ID.
For each catalog field, record its source, transformation and any ambiguity.
Distinguish annotated instrument mappings, metadata keyword inference and fallback
`other`; distinguish single-instrument labels from priority-selected roles for
multi-instrument sounds. Quantify missing/invalid/non-finite BPM, missing key or
mode, malformed keys, conflicts and role origins for both catalogs.

Code inspection identified these behaviors to measure against raw records:

- `defined_tempo` uses `any`, although its docstring says consensus.
- Instrument flags use `count >= n/2`, accepting ties.
- BPM uses the upper middle sorted value for even annotation counts, without
  checking agreement or restricting values to records with defined tempo.
- Key and mode take their first non-empty values independently, so they can
  originate from different annotators and depend on input order.
- Key formatting treats a missing/unrecognized mode like major notation.
- Full catalog role selection uses instrument priority or keyword inference;
  its construction does not apply the proxy's valid-loop selection criteria.

These are observed implementation behaviors, not measured prevalence or proof
of the intended source policy. Do not automatically replace them with new
consensus rules. Verify source documentation before adopting any correction.

### 4. Define evaluation eligibility and make evidence-backed corrections

Propose explicit, versioned eligibility flags per field with exclusion reasons.
Inferred roles cannot serve as independent role ground truth; broad mappings
such as chords→keys need their limits stated. Conflicting BPM and incomplete or
conflicting key/mode annotations remain excluded pending a documented resolution.
Keep searchable-library membership separate from evaluation eligibility. Preserve
provenance even for excluded records, and identify shared audio groups so later
benchmark splits can avoid duplicate leakage. Agreement does not prove musical
correctness or stylistic relevance.

If evidence supports implementation changes, add focused regression tests first,
write corrected catalogs to versioned outputs, and compare before/after fields
and proxy membership. Preserve original inputs and catalogs. Record adopted
policies in decisions; keep unsupported choices as TODO with affected subsets
excluded. Source verification needed here belongs to execution, not this plan.

### 5. Verify and publish the audit evidence

Proposed outputs under ignored `data/processed/fsld_audit/`: `summary.json`,
`identity_crosswalk.parquet`, `field_provenance.parquet` and `exceptions.json`.
Use deterministic ordering; separate run timestamps from comparable findings.
The report should still be written when input inconsistencies are found, with
an unsuccessful exit for structural failures; label uncertainty should be
reported explicitly without masquerading as an integrity failure.

Test malformed annotations, absent metadata, missing files, duplicate bytes,
proxy/full mismatches, tied instrument votes, conflicting tempo, even-count BPM,
mixed-source key/mode, invalid keys and inferred/multi-instrument roles using
small fixtures. Run the existing suite and the audit on both local catalogs;
rerun to verify stable findings. Proposed commands once implemented:

```bash
.venv/bin/python -m pytest tests -q
.venv/bin/python scripts/audit_fsld_catalogs.py --root . --output-dir data/processed/fsld_audit
```

Save a dated experiment note and register it in the experiment index. Map all
six acceptance criteria to report sections, commands and any correction tests;
then synchronize this task, its registry, RM-001 and project status. Completion
unblocks TASK-003; unresolved scientific questions may remain only with explicit
limitations and evaluation exclusions as permitted by the acceptance checklist.

## Acceptance criteria

- [x] Both catalogs are audited; reported counts are measured and reproducible.
- [x] Duplicate audio and proxy/full identity consistency are explicitly reported.
- [x] Missing BPM/key and annotated versus inferred roles are quantified.
- [x] Consolidation/documentation discrepancies are resolved or explicitly recorded
  as unresolved limitations that exclude affected fields from ground-truth evaluation.
- [x] Source ID and label provenance are traceable, with eligible evaluation
  subsets distinguished from the searchable library.
- [x] Commands, outcomes, and any correction tests are linked as verification evidence.

## Verification evidence

Implementation and the local audit are recorded in the
[dated experiment](../experiments/2026-11-05-fsld-catalog-audit.md).
The reusable [audit](../../src/musa/data/audit.py), [CLI](../../scripts/audit_fsld_catalogs.py)
and [fixtures](../../tests/test_audit.py) preserve original inputs and produce
separate corrected catalogs, provenance, identities and per-field eligibility.
The implementation is committed and pushed in [PR #14](https://github.com/valeesGB/MUSA/pull/14),
which links issue #2 through `Closes #2`. The issue was reopened to remain open
during review and close on merge; implementation acceptance remains complete. All six acceptance criteria are linked to the experiment's
[acceptance/evidence mapping](../experiments/2026-11-05-fsld-catalog-audit.md#acceptance-and-verification-evidence):
35 tests passed, both full local audit runs exited `0`, zero structural failures,
and all 14 comparable artifacts are byte-identical. Original catalogs/inputs and
sample IDs are preserved. Historical count discrepancy remains explicit; no
independent musical-validity or stylistic-relevance claim is made.

## Blockers and next action

- Blockers: none. Historical count reconciliation remains an explicitly recorded
  limitation; conflicting/incomplete labels are excluded from evaluation per field.
- Next action: [TASK-003](TASK-003-retrieval-contracts.md), now unblocked.
  Contracts/ID migration are outside this completed audit.

## Related files and memory

- [Schemas](../../src/musa/data/schemas.py), [annotation loader](../../src/musa/data/fsld_loader.py),
  [sampler](../../src/musa/data/sampler.py), [catalog](../../src/musa/data/catalog.py),
  [pipeline](../../src/musa/data/pipeline.py).
- [Dataset verification](../../scripts/verify_fsld_datasets.py).
- [Dataset specification](../datasets/fsld.md) and [decisions](../decisions.md).
- [Dataset index](../datasets/index.md); published 9,455 is traced to sources,
  but its discrepancy from the archive remains unresolved in the experiment.

## Change history

- 2026-11-05: Created the first actionable task; audit execution remains pending.
- 2026-11-05: Updated navigation and linked the historical count discrepancy;
  audit status and acceptance evidence remain unchanged by the documentation migration.
- 2026-11-05: Linked GitHub issue #2 during decomposition; existing audit scope,
  acceptance criteria and todo status are preserved.

- 2026-11-05: Completed all six criteria with the linked audit experiment, separate
  formatting corrections, 35 passing tests and identical repeat artifacts.

- 2026-11-05: Published PR #14 and reopened issue #2 under the user-required
  PR delivery workflow. Review/merge is pending; no merge was requested.

## Review state update — 2026-11-05

[PR #14](https://github.com/valeesGB/MUSA/pull/14) merged into `main` on
2026-11-05 (verified with `gh pr view 14 --json state,mergedAt`). Issue #2 is
closed by the merge. Earlier open/reopened publication wording describes the
historical review state. TASK-003 dependency is satisfied.
