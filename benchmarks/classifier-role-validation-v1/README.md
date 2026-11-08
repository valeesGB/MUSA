# FSLD role-score validation v1

Separate validation of summed Essentia outputs against existing audited MUSA/FSLD
role annotations. No mapping tuning, production adoption or generated-domain claim.

- `protocol.json`: predeclared before scores (`f138d75`); thresholds/acceptance and uncertainty.
- `previous.sha256`: preservation hashes for every previous classifier artifact.
- `mapping.json`: frozen exact instrument-family summation profile.
- `development.json`, `heldout.json`: 339 whole-loop references, source/audio/annotation
  hashes, explicit role labels, uploader-component groups and annotation counts;
  frozen at `9978285`, no cross-split group/byte overlap.
- `reference-provenance.json`: input/mapping/adapter fingerprints and source selection support.
- `development-initial-attempt.json`, `initial-attempt-thresholds.json`: original
  unsuccessful development pass, preserved without feeding held-out evaluation.
- `recovery-diagnostic.json`: native failure cascade versus fresh-model evidence.
  Fix committed at `07fe817`; errors remain errors, with no retries or padding.
- `development-predictions.json`, `heldout-predictions.json`: corrected-run full native
  vectors, raw role aggregates, errors, recovery counts, timing and source bindings.
- `thresholds.json`: corrected development-only fitted raw-sum thresholds, committed
  before held-out inference.
- `summary.json`, `metrics.md`: class-specific threshold metrics, uploader-cluster
  uncertainty, explicit eligibility checks, coverage and separate argmax diagnostic.
- `run.json`: final artifact/code/log hashes and environment.

[Experiment](../../docs/experiments/2026-11-08-fsld-role-score-validation.md) owns
commands/observations; [reference note](../../docs/datasets/fsld-role-validation.md)
owns annotation/split semantics. Audio and full logs remain ignored. Sums are not
probabilities. Unsupported vocal/fx/other coverage remains explicit.
