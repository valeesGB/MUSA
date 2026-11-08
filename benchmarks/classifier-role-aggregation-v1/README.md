# MUSA role-score aggregation v1

Numerical postprocessing of existing Essentia vectors, not a new inference or
role-validation run. Native scores and v1/v2/v3 feasibility artifacts are unchanged.

- `mapping.json`: exact snapshot of the packaged, configurable family-proxy profile.
- `summary.json`: source/export/code/mapping hashes, 480-record replay evidence,
  unmapped labels and raw-sum ranges. Large augmented export stays under ignored data/.
- `verification.json`: follow-up CLI, independent 480-record NumPy sums and three
  live audio replays, all with zero numerical difference; verifier/log hashes.
- `previous.sha256`: byte-preservation receipt for all prior feasibility artifacts.

[Design](../../docs/design/classifier-role-score-sums.md) owns mapping/semantics;
[verification](../../docs/experiments/2026-11-08-classifier-role-score-sums.md)
owns commands and checks. Sums are unnormalized, can exceed one and have no
validated role thresholds. Unsupported fx/other roles remain null, not zero.
