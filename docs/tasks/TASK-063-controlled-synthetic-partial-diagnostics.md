# TASK-063 · Add partial-attribute diagnostic replay to RM-007

| Field | Value |
| --- | --- |
| ID | TASK-063 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | done |
| Created | 2026-11-21 |
| Updated | 2026-11-21 |
| Dependencies | TASK-058 |

## Objective

Add a reproducible, artifact-only partial-attribute `Hit@1/5/10` diagnostic and
`Hit@10` decomposition chart to RM-007 without rerunning model inference or
altering any saved `.json.gz` ranking files.

## Prerequisites and constraints

- Verified TASK-058 rankings (`clap.json.gz`, `mulan.json.gz`, `clamp3.json.gz`,
  `random.json.gz`, `metadata.json.gz`) in
  `docs/experiments/artifacts/controlled-synthetic-v1-retrieval/`.
- All five `.json.gz` ranking SHA-256 digests must remain byte-identical.
- Report explicit applicable denominators for universal (`N = 125`) and
  subset-applicable (`tempo`/`groove` `N = 65`, `key` `N = 40`, `pitch`
  `N = 60`) attributes.

## Implementation steps

1. Implement `partial_attribute_diagnostics` in
   [controlled_synthetic_metrics.py](../../src/musa/generated/controlled_synthetic_metrics.py)
   and integrate it into `measure(...)` with an exact-match consistency guard.
2. Add `--partial-output` support (`plot_partial_attributes`) to
   [plot_controlled_synthetic_top_k.py](../../scripts/plot_controlled_synthetic_top_k.py).
3. Regenerate `metrics.json`, `SHA256SUMS`, and `partial-attributes.png` purely
   from saved rankings, add unit + replay tests, and document the diagnostic in
   the RM-007 retrieval experiment report.

## Deliverables

- Updated [controlled_synthetic_metrics.py](../../src/musa/generated/controlled_synthetic_metrics.py),
  [plot_controlled_synthetic_top_k.py](../../scripts/plot_controlled_synthetic_top_k.py),
  and [test_controlled_synthetic_metrics.py](../../tests/test_controlled_synthetic_metrics.py).
- Updated `metrics.json`, `SHA256SUMS`, and new `partial-attributes.png` under
  [controlled-synthetic-v1-retrieval](../experiments/artifacts/controlled-synthetic-v1-retrieval/).
- Updated [RM-007 retrieval report](../experiments/2026-11-21-rm007-controlled-synthetic-retrieval.md).

## Acceptance criteria

- [x] `partial_attribute_diagnostics` is implemented in `controlled_synthetic_metrics.py` and replayed automatically by `scripts/evaluate_controlled_synthetic.py`.
- [x] All five saved ranking `.json.gz` files keep their exact prior SHA-256 checksums; updated `metrics.json` (`1ebefcec6a6720fd787bd649c27e922596c3d083db69e39dd3a75adfe682b7ba`) and `SHA256SUMS` pass artifact-only replay.
- [x] `partial-attributes.png` and `Hit@1`/`Hit@10` partial-attribute tables are published in the RM-007 retrieval experiment report.
- [x] Hand-ranked and published-replay tests pass alongside the full test suite.

## Verification evidence

- Verified on `2026-11-21` without model inference or WAV access:
  - `shasum -a 256 -c docs/experiments/artifacts/controlled-synthetic-v1-retrieval/SHA256SUMS` — 6/6 `OK`; all 5 `.json.gz` ranking digests verified byte-identical to TASK-058.
  - `uv run --no-sync python -m scripts.evaluate_controlled_synthetic docs/experiments/artifacts/controlled-synthetic-v1-corpus docs/experiments/artifacts/controlled-synthetic-v1-retrieval` — `replayed_ok: true`.
  - `PYTHONPATH=src:. uv run --no-sync --with 'matplotlib==3.10.7' python -m scripts.plot_controlled_synthetic_top_k ... --partial-output .../partial-attributes.png` — rendered and visually inspected.
  - `uv run --no-sync pytest tests/test_controlled_synthetic_metrics.py -v` — 3/3 passed.
- Tracking: [Issue #139](https://github.com/valeesGB/MUSA/issues/139) · [Tracker #116](https://github.com/valeesGB/MUSA/issues/116) · [PR #140](https://github.com/valeesGB/MUSA/pull/140) (open against `dev/rm-007-task-058-retrieval`, branch `dev/rm-007-task-063-partial-diagnostics`).

## Blockers and next action

- Blockers: none.
- Next action: review and merge [PR #140](https://github.com/valeesGB/MUSA/pull/140) (`Closes #139`, `Part of #116`).

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-058](TASK-058-controlled-synthetic-retrieval.md),
[RM-007 retrieval report](../experiments/2026-11-21-rm007-controlled-synthetic-retrieval.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered and completed TASK-063 partial-attribute diagnostic replay.
