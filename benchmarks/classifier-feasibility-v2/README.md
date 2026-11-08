# Classifier presence feasibility v2

Separate TASK-027 reassessment; v1 remains byte-for-byte unchanged. No generated
examples, prompt-derived truth, exclusivity claim or retrieval pilot.

- `protocol.json`: committed before new inference (`e361c32`), exact selection,
  taxonomy mappings, threshold search and per-class acceptance criteria.
- `v1.sha256`: complete preservation receipt for the original v1 artifacts.
- `development.json`, `heldout.json`: OpenMIC original audio inventories,
  aggregate sparse labels, explicit unknowns, source identity, artist/track groups
  and hashes; frozen before inference (`c605666`). Audio/weights remain ignored.
- `reference-provenance.json`: archive/metadata hashes and per-class support.
- `*-inference-audit.json`: nine original source clips per model, exact replay,
  input/configuration checks and full exploratory duration/patch variant vectors.
- `v1-exploratory.json`: ranking, score distributions and expanded development-only
  threshold search over already-inspected v1; annotation-agreement diagnostics.
- `*-development.json`, `*-heldout.json`: complete ordered native vectors,
  failures, runtime, manifest/protocol/model-list/runner hashes.
- `*-thresholds.json`: development-only fitted thresholds and bound manifests,
  committed before held-out inference.
- `summary.json`, `metrics.md`: offline deterministic class-specific assessment,
  unknown coverage, ranking and precision/recall uncertainty.
- `run.json`: final provenance, runtime and log integrity receipt.

[Experiment](../../docs/experiments/2026-11-08-classifier-presence-feasibility.md)
owns observations and limitations; [reference specification](../../docs/datasets/openmic-presence-feasibility.md)
owns annotation semantics. Strings has no matched reference annotation, with no
violin/cello substitution. Bass and drums mappings have disclosed subtype limits.

Replay metrics without models, audio or network:

```sh
uv run --no-sync python scripts/validate_instrument_presence.py summarize
uv run --no-sync python scripts/report_instrument_presence.py
sha256sum --check benchmarks/classifier-feasibility-v2/v1.sha256
```

No saved threshold is adopted for a generated-audio screen. Both v1 and v2 held-out
scores are now inspected and cannot be reused for future confirmatory tuning.
