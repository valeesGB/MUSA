# Generated-audio analysis verification

## State

Recorded TASK-031 software and bounded real inference observations. No independent
annotations acquired; test observations are explicitly test-only. Classifier
quality and final musical labels remain unvalidated.

## Updated

2026-11-09.

## Related records

[TASK-031](../tasks/TASK-031-audio-screening.md),
[design and commands](../design/generated-analysis-v1.md),
[prior generation inputs](2026-11-09-audio-generation.md),
[machine report](artifacts/generated-analysis-v1/report.json).

## Question and reproducibility context

Branch `issue-61-generated-analysis` starts from roadmap revision `f6516c7`
(merged PR #77). Analysis implementation SHA-256, full producer/runtime configuration,
policy SHA-256, source/output manifest hashes, audio hashes, numerical measurements,
four scores and complete latest labels are in the machine report. The working-tree
implementation was held fixed during the real run. Python 3.12 repository `.venv`
provides the pinned CLAP stack (torch 2.5.1, numpy 1.26.4, transformers 4.51.3),
verified checkpoint and cached tokenizer, CPU device, frozen encoder seed 42.

Inputs are copies of `data/generated/smoke-v1` (four originals) and
`data/generated/smoke-repeat-v1` (one original), five previously generated ten-second
44100-Hz stereo FLOAT WAVs. No generation occurred. Outputs stay ignored under
`data/generated/analysis-smoke-v1`; report JSON is tracked. Primary collection,
original diagnostic bundles, frozen protocol/plan and production artifacts stay unchanged.

## Commands

From repository root:

```sh
uv run pytest tests/test_generated_analysis.py -q
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python scripts/report_generated_analysis.py
uv run pytest -q
uv run python scripts/validate_generated_plan.py
git diff --check
git diff --name-only roadmap/rm-003-generated-audio -- benchmarks src/musa/retrieval src/musa/screening tests/fixtures data
```

The report command requires a fresh `data/generated/analysis-smoke-v1` destination.
It copies both source bundles, loads the pinned encoder once, processes each copy,
replays each copy, verifies stable manifest hashes, reloads the graph and checks PCM.
It asserts source/primary manifest hashes are unchanged. No network download is
needed with the already cached checkpoint/tokenizer.

## Outputs and observations

- Full suite: 285 passed, two existing Starlette/librosa warnings.
- Seven focused tests pass, covering duplicate-byte synthetic joins, actual
  partial acoustic failures on silence, finite four-score retention and abstention,
  unsupported key, null receipts, source corruption, cache reuse/configuration
  invalidation/corruption, interrupted pre-commit recovery, copied-root portability,
  unchanged replay, measured units/domains, consecutive automatic supersession,
  unchanged unsupported fields, matching independent review imports, disagreements,
  rejected reviews, missing resources, mismatched hashes and independent-label
  preservation. All observations in these tests are software fixtures.
- Real first pass: five descriptors and five predictions, zero descriptor-field or
  role inference failures; zero cache hits. Replays: five descriptor and five role
  cache hits, identical manifests and record counts. Original four-clip copy has
  172 records; repeated-clip copy has 115. All 48 attempts remain present per bundle.
- Latest labels: 20 ineligible measurements (estimated BPM, LFER, Hz centroid,
  linear RMS), 15 unresolved fields (role, key, instrument). All five roles abstain;
  both validation receipts are null; instrument diagnostics absent; keys unsupported.
  Historical initial labels are retained. No independent/silver label exists.
- Source bundles and primary manifest hashes remain unchanged; primary collection
  remains 48 scheduled, zero audio. Frozen validator retains 48 attempts, 24 families,
  12 attempts per role, 480 requested seconds; plan/protocol hashes match the receipt.

## Interpretation and limits

This verifies implementation, integrity and repeatable processing on the existing
five diagnostics. Numerical descriptors and CLAP similarities establish no musical
accuracy or independent reference labels. The repeated-seed WAVs have different
container hashes and therefore separate cache entries, despite identical PCM in the
prior generation experiment. No thresholds, silver promotion, full 48-attempt run,
production retrieval change, acquisition or classifier validation occurred.
Independent acquisition/validation remain TASK-035/037; collection remains TASK-032.
No manuscript change or thesis build.

Delivery: [PR #78](https://github.com/valeesGB/MUSA/pull/78) targets `roadmap/rm-003-generated-audio`,
open for review and unmerged. Issue #61 remains open until merge.
