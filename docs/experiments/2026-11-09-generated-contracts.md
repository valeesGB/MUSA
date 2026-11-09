# Generated contracts verification

## State

Recorded software observations. TASK-029 acceptance complete; no generated audio
collection, acquired independent annotations or classifier validation.

## Updated

2026-11-09.

## Related records

[TASK-029](../tasks/TASK-029-synthetic-contracts.md),
[specification](../datasets/generated-contracts-v1.md),
[RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md).

## Question and reproducibility context

- Revision: dedicated `issue/59-generated-contracts` branch from the roadmap branch;
  this note accompanies the scoped implementation commit.
- Inputs: frozen generated-v1 protocol/plan/receipt and artificial JSON fixtures
  in `tests/fixtures/generated-v1/`. No real annotation or generation data.
- Environment: uv-managed Python 3.12.14, Pydantic 2.14.3; existing repository lock.
- Parameters: 48 scheduled requests, 24 families, 12 requests per role. No runtime
  generator selected and no classifier inference performed. Audio checks use
  temporary 8 kHz mono zero PCM (800 frames); no large audio artifacts committed.

## Commands

From repository root:

```sh
uv run python scripts/export_generated_contracts.py
uv run pytest tests/test_generated_contracts.py -q
uv run pytest -q
uv run python scripts/validate_generated_plan.py
uv run python scripts/validate_generated_inventory.py tests/fixtures/generated-v1/successful.json
git diff --check
```

Fixtures were exported through `export_inventory` from the deterministic
`scheduled`, `successful` and `independent` factories in the contract test module;
`failures.json` adds failed/decode-failed/interrupted events to scheduled rows.
These factories describe fixture observations only. Schema regeneration is checked
against `Inventory.model_json_schema()` by the suite.

## Outputs and observations

- 44 focused tests and 233 full-suite tests pass. Two existing warnings concern
  Starlette/httpx deprecation and an FFT window longer than a short test signal.
- JSON round trips and checksum verification pass for all four fixture envelopes.
  Inventory-only validation reports 48 attempts, one artificial audio entry, zero
  annotations and `audio_bytes_verified: false` with an explicit warning.
- Tests cover terminal success/failure, interrupted/idempotent recovery, diagnostic
  retry preservation, abstention, partial measurements, unavailable resources,
  multiple roles, disagreements, unresolved reviews and superseded label history.
- Rejections include duplicate IDs, missing/family-altered requests, dangling/wrong
  evidence sources, hash mismatches, invalid producer config digest, nonfinite and
  incompatible field values, traversal, decoded dimensions and symlink escapes.
- Temporary audio byte verification passes for two distinct source identities
  sharing bytes. Mutated bytes fail validation. No content-based identity collapse.
- Frozen plan hash remains
  `9bdf11f03a6161dd811e172d73098f3cbe537d970370235606b7e439b72cf81d`;
  protocol hash remains
  `65eae1563ca032e9ab051d6a581f69c53819c7a48c17a8a362d1c3dc8e1442ed`.
- Git diff checks show no changes to frozen benchmark files, production retrieval,
  FSLD ingestion, existing fixtures or artifacts. Only new generated fixtures and
  schemas are added; no dependency or manuscript changes. `git diff --check` passes.
- Live issue #59 is open and readable through authenticated `gh`; the GitHub
  connector returns 404, so publication uses the available CLI fallback.

## Interpretation and limits

Schema/provenance consistency and byte integrity are executable checks. They do
not establish musical validity, actual rater independence or generator compliance.
TASK-030 must pin and exercise execution/recovery. TASK-035/037 must verify the
resource addendum and acquire blinded independent observations. Generated-domain
validation receipts remain null in fixtures; M5/M6 remain pending. Production
retrieval integration and pipeline execution are outside #59.

Delivery: [PR #76](https://github.com/valeesGB/MUSA/pull/76) targets `roadmap/rm-003-generated-audio`,
open for review and unmerged. Issue #59 remains open.

## PR #76 conflict resolution — 2026-11-09

Merged the roadmap branch at `ac86bed` (including merged PR #75). Preserve
the record-bundle models/API and validator; isolate inventory models in
`musa.generated.inventory_models` and update the inventory helper/test imports.
The [earlier bundle verification](2026-11-09-generated-bundle-contracts.md) is
retained separately. Both formats remain distinct; no automatic conversion.

Combined verification: `uv run pytest -q` passes 266 tests (two existing
warnings). `uv run python scripts/validate_generated_plan.py` verifies the
unchanged freeze; inventory CLI verification and `git diff --check` pass.
PR #76 remains open and unmerged; live issue #59 remains open.
