# Generated contract verification

## State

Recorded software observations; TASK-029 acceptance. No generation, acquired
annotation, inference or classifier-quality measurement.

## Updated

2026-11-09.

## Related records

[TASK-029](../tasks/TASK-029-synthetic-contracts.md),
[design](../design/generated-contracts-v1.md), [experiment index](index.md).

## Question and reproducibility context

Verify a portable, source-aware generated dataset contract while preserving FSLD
contracts and TASK-028's frozen bytes. Revision: `issue-59-generated-contracts`,
based on `roadmap/rm-003-generated-audio`; source/test changes accompany this note.
Environment: repository uv environment, Python 3.12, locked dependencies.
Inputs: frozen protocol and plan, plus offline pytest fixtures in
`tests/test_generated.py`. Fixtures create a checksummed bundle under pytest's
temporary root with all 48 attempts, then copy it to a new root. Audio bytes are
placeholders; independent observations and generator provenance are test data.
No private rater information or actual generation output is involved.

## Commands

From repository root:

```sh
uv run pytest tests/test_generated.py -q
uv run pytest -q
uv run python scripts/validate_generated_plan.py
git diff --check
git diff --name-only roadmap/rm-003-generated-audio -- benchmarks src/musa/retrieval src/musa/screening tests/fixtures data
```

The focused suite also runs the actual command-line validator with a supplied
temporary manifest: `uv run python scripts/validate_generated_contracts.py <manifest>`.

## Outputs and observations

- 33 focused tests pass, including JSON round trips, copied-root portability,
  CLI invocation, success/scheduled/generation/decode/interruption states,
  diagnostic retries, derived audio, partial measurement failure, abstention,
  inference failure, unknown/multiple/ambiguous roles, rejected/uncertain semantic
  dispositions and superseded labels retaining original disagreement.
- Full suite: 222 passing tests; two existing warnings (Starlette httpx
  deprecation and short-signal librosa FFT). Existing FSLD fixtures pass unchanged.
- Reject duplicate identities/JSON keys/label versions, wrong hashes, dangling
  evidence/parent/history references, terminal replay, invalid provenance, unsafe
  paths including symlink escape, synthetic IDs in FSLD envelopes, invalid
  numeric domains, missing field labels and unsupported independent-label claims.
- Frozen validator: 48 attempts, 24 families, 12 per role, 480 requested seconds;
  plan `9bdf11f03a6161dd811e172d73098f3cbe537d970370235606b7e439b72cf81d`,
  protocol `65eae1563ca032e9ab051d6a581f69c53819c7a48c17a8a362d1c3dc8e1442ed`.
- Diff whitespace check passes. Preservation diff above is empty: no frozen
  benchmark, retrieval/screening source, existing fixture or tracked data changes.

## Interpretation and limits

These results verify software shape, relational integrity and portability, not
musical correctness or actual decoding. Producers must verify finite nonempty PCM
before writing usable receipts. Resource-addendum checksums do not verify listener
competence. Labels remain unresolved without independent evidence; validation and
M5/M6 remain pending. No production ingestion or LaTeX edit/build is involved.

Delivery: [PR #75](https://github.com/valeesGB/MUSA/pull/75), open and unmerged against
`roadmap/rm-003-generated-audio`. Issue #59 remains open during review.

Delivery-state update (2026-11-09): PR #75 merged into the roadmap branch at
15:49:50Z; issue #59 was closed by that merge. The earlier open-review description
above is historical. TASK-030 reuses the merged record-bundle API.
