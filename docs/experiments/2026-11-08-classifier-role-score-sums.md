# MUSA role-score summation adapter verification

## State

Recorded implementation/numerical checks only; role classification accuracy and
calibration unmeasured. No new classifier inference or retrieval experiment.

## Updated

2026-11-08.

## Related records

[Design and exact mapping](../design/classifier-role-score-sums.md),
[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[numerical receipt](../../benchmarks/classifier-role-aggregation-v1/summary.json),
[prior v3 reference experiment](2026-11-08-classifier-precision-confirmation.md).

## Question and reproducibility context

The user requested aligning classifier scores to MUSA by summing subclass outputs.
Repository/GitHub readback: PR #68 and issue #57 open, branch
`issue-57-classifier-feasibility`, remote head `bb45ec0`. Existing dedicated branch
and PR retained; no merge. Prior v1/v2/v3 artifacts remain unchanged.

Implement reusable `musa.screening.aggregate_role_scores`, versioned packaged JSON
mapping and offline ledger export. The default maps 35 native labels to five
supported instrument-family proxies, leaves five native labels unmapped and returns
null for unsupported fx/other groups. The design owns exact memberships and
role/instrument limitations. Mapping semantics are heuristic; no validated role
label, absence inference or probability calibration is claimed.

Inputs: committed v3 Essentia held-out ledger, 480 complete native 40-score vectors.
Output: ignored `data/processed/essentia-musa-role-sums-v1.json`, preserving all native
records with a separate aggregation object. No audio/model loading or network is
needed. The receipt records source/export/code/config hashes and raw-sum ranges.

## Commands

```sh
uv run --no-sync pytest tests -q
uv run --no-sync python scripts/aggregate_classifier_roles.py \
  --input benchmarks/classifier-feasibility-v3/essentia-heldout.json \
  --output data/processed/essentia-musa-role-sums-v1.json
uv build --wheel --out-dir /tmp/musa-role-sums-build
uv run --no-sync python -I -c 'import sys; sys.path.insert(0,"/tmp/musa-role-sums-build/musa-0.1.0-py3-none-any.whl"); from musa.screening import load_role_mapping; assert len(load_role_mapping()["roles"]) == 7; print("Wheel resource import: PASS")'
sha256sum --check benchmarks/classifier-role-aggregation-v1/previous.sha256
```

Existing exports are refused; use a new output path for replay. Numerical results
replay exactly; export creation timestamps and output paths may differ. The wheel
build's local `build/` directory was removed after verification; wheel stays in
`/tmp`. No dependency/lockfile changes or LaTeX edits.

## Outputs and observations

- 236 tests pass, two existing warnings. New checks cover sums above one, native
  label reordering, explicit cross-role overlap, unmapped labels, unsupported
  groups, failed predictions, invalid vectors/mappings and native-file preservation.
- All 480 existing native records are preserved exactly; every aggregate replays
  exactly using the current API. Native failures: zero in this source ledger.
- Real raw-sum maxima: bass 0.811, drums 1.025, keys 1.267, lead 2.298, vocal 0.730.
  Scores above one occur in 1/480 drums, 55/480 keys and 190/480 lead outputs;
  these are valid sums, not probabilities. Both unsupported roles are null in 480/480.
- Built wheel includes the JSON mapping; isolated wheel-resource import passes.
  Prior artifact checksum receipts, v3 run receipt and changed Markdown targets
  are checked alongside `git diff --check`.

## Interpretation and limits

This satisfies the requested output transformation. It does not improve the native
classifier or demonstrate role recognition: chords versus melody requires evidence
beyond instrument identity. More subclasses can inflate one role's total relative
to another, and overlapping native labels can count the same event multiple times.
No normalization, clamping, argmax, old-threshold reuse or accuracy metric is added.
New role evaluation must be separately predeclared; previous reference results and
negative findings remain unchanged. PR #68 stays open for review; issue #57 open.


## Follow-up end-to-end verification — 2026-11-08

User requested verification after implementation. Re-ran all 236 tests (two existing
warnings), exported a new complete 480-record ledger through the actual CLI and
independently summed native score-matrix columns with NumPy. Maximum absolute
difference: **0.0** across all five supported roles and 480 recordings. Native
records/source bytes remain unchanged. CLI returns exit 2 for overwrite and NaN
input; no invalid output file is created. A clearly synthetic decode-failure
fixture propagates null roles and the original error through the CLI.

The isolated `.venv-screening` initially lacked the local `musa` package. Installed
only that editable project with `--no-deps`; locked dependencies and model bytes
were not changed. This is a setup requirement for calling the adapter from the
model environment, now documented in the design. No aggregation logic fix was needed.

A new repeatable verifier also runs three original ten-second references through
actual pinned Essentia audio loading, embeddings, head and role adapter. Selection:
first v3 piano-positive, guitar-positive and piano-negative primary reference in
manifest order. These references are already inspected, so this is functional
smoke evidence, not new confirmation or role accuracy evaluation. Native-vector
replay and independent role-column sums have maximum difference **0.0** on all
three clips. Existing native Essentia scheduler warnings persist; they do not
replace the recorded replay/shape evidence or resolve the earlier golden-output limit.

```sh
uv pip install --python .venv-screening/bin/python --no-deps -e .
uv run --python .venv-screening/bin/python --no-project python scripts/verify_classifier_role_scores.py --live
# For only saved-score/CLI checks, omit --live; no audio or model loading required.
```

[Verification receipt](../../benchmarks/classifier-role-aggregation-v1/verification.json)
records input IDs/hashes, exact differences, CLI/failure checks and verifier hash.
Temporary exports/live log stay under ignored data/. Prior v1–v3 artifacts are
unchanged. This verifies implementation, not the semantic family-to-role mapping,
probability calibration or an argmax decision rule. PR #68 remains open and unmerged.
