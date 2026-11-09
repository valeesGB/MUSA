# Automatic assessment of the generated collection

## State

Recorded technical observations for TASK-037 under amendment v1. Musical accuracy
is unassessed; no independent annotations or validation receipts were created.

## Updated

2026-11-09.

## Related records

[Amendment](../evaluation/generated-automatic-assessment-v1.md),
[TASK-037](../tasks/TASK-037-generated-classifier-validation.md),
[collection evidence](2026-11-09-generated-collection.md),
[report](artifacts/generated-assessment-v1/assessment.md),
[checksums](artifacts/generated-assessment-v1/checksums.json),
[replay receipt](artifacts/generated-assessment-v1/verification.json).

## Question and reproducibility context

Assess existing automatic evidence without modifying the source collection.
Branch `issue-70-automatic-assessment` starts at roadmap commit `742fc6d`.
Input: `data/generated/primary-v1`, manifest SHA-256
`3a32e4e0d212a901f2bcabff8b8175cf93781f9238cd801942be924e8f977cff`.
Original plan/protocol hashes are bound in the amendment; freeze bytes unchanged.
Use repository `.venv` via uv, with existing analysis dependencies. No inference,
new model, annotation acquisition or threshold fitting occurs during reporting.
Existing per-record preprocessing, producer runtime/configuration and policy
hashes are retained in the JSON report. The script and auditor hashes bind the
report implementation; inputs/seeds remain those of the original collection.

## Commands

From repository root:

```sh
uv run python scripts/report_generated_assessment.py \
  --bundle data/generated/primary-v1 \
  --output docs/experiments/artifacts/generated-assessment-v1
uv run pytest tests/test_generated_assessment.py tests/test_generated_collection_audit.py -q
uv run pytest -q
```

Replay verification invokes `export` twice, compares all output file hashes and
hashes every source file before/after; the receipt records the result. The source
snapshot includes manifest, records, audio and ancillary files (1,213 files).
To reproduce the byte checks:

```python
from pathlib import Path
from scripts.report_generated_assessment import export
from musa.retrieval.contracts import file_hash
root = Path('data/generated/primary-v1')
output = Path('docs/experiments/artifacts/generated-assessment-v1')
def snapshot(path):
    return {str(p.relative_to(path)): file_hash(p)
            for p in path.rglob('*') if p.is_file()}
before = snapshot(root)
export(root, output)
first = snapshot(output)
export(root, output)
assert snapshot(output) == first
assert snapshot(root) == before
```

## Outputs and observations

- Amended acceptance passes: all 48 terminal attempts reconciled, all technically
  usable, total duration 480 seconds, no duration deviation or byte duplicate group.
- Five descriptor fields cover all 48 originals without missing values or failures.
- Complete four-role CLAP scores retained for all 48; all abstained, zero failures.
- Latest states: 192 measurement fields, 144 unresolved role/key/instrument fields;
  no independent labels or eligible reference fields. Histories and evidence retained.
- Repeated export produces identical JSON/Markdown/checksum bytes; all 1,213 source
  files remain unchanged. Machine receipt binds the JSON and source manifest.
- Five focused report/auditor tests pass, covering terminal failures, missing
  analysis, tampered audio, invalid measurement domains, duplicate grouping,
  unresolved fields, provenance, output location and deterministic source preservation.

- Full suite: 306 passed with two existing Starlette/librosa warnings. Frozen-plan
  verification and `git diff --check` pass. No LaTeX changes/build required.

## Interpretation and limits

Completion establishes pipeline integrity and coverage only. Accuracy, per-role
precision/recall/F1, confusion matrix, tempo/key/instrument correctness and
inter-annotator agreement are not_assessed/no_independent_reference. Requested
BPM is exported solely as intent. Numerical domains and PCM integrity provide no
musical-quality evidence. Original frozen protocol, receipt, source bundle,
production contracts and classifier policies are unchanged. Listening materials
remain optional future work. TASK-034 owns release/access/license documentation;
this report does not publish audio or complete that task. No manuscript edit.

Delivery: [PR #81](https://github.com/valeesGB/MUSA/pull/81) targets `roadmap/rm-003-generated-audio`, open/unmerged;
#70 remains open until merge.
