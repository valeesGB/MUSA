# Precision-focused classifier feasibility v3

Bounded TASK-027 follow-up on piano/guitar; all six original targets remain in
scope. V1/v2 artifacts are unchanged. No generated-domain or exclusivity claim.

- `protocol.json`: precision-focused threshold rule, fresh-selection rules,
  sample-size assumptions, uncertainty/acceptance and conditional follow-up;
  committed at `c5a0775` before fitting or new inference.
- `previous.sha256`: preservation receipt for every v1/v2 artifact.
- `sample-plan.json`: illustrative exact binomial count-gate planning, not measured performance.
- `heldout.json`: 480 fresh original OpenMIC recordings with explicit sparse
  annotations, primary selection strata, public identity/license fields and hashes.
  Every previous v2 artist/recording is excluded; no previous byte duplicates.
- `reference-provenance.json`: verified archive/source hashes and 120-positive/
  120-negative support per target.
- `thresholds.json`: development-only candidate diagnostics, fitted thresholds or
  abstention, unchanged F1 comparators and bound source/manifest hashes.
  This and the manifest were committed at `de6100d` before either model inferred.
- `*-heldout.json`: all native ordered vectors, errors, timing, runner/setup,
  threshold/manifest/protocol/model-list hashes. Audio/weights remain ignored.
- `summary.json`, `metrics.md`: frozen-threshold assessment and paired descriptive
  F1 comparators; standardized 50/50 precision, recall, AP/AUROC and uncertainty.
- `strings-reference-audit.json`: pinned MedleyDB metadata/release counts,
  source/member hashes and verified sample coverage; no strings inference.
- `run.json`: final environment, artifacts, source hashes and runtime receipt.

The [experiment](../../docs/experiments/2026-11-08-classifier-precision-confirmation.md)
owns findings and commands. [Reference specification](../../docs/datasets/classifier-precision-references.md)
owns labels/splits; [strings access audit](../../docs/datasets/strings-reference-access.md)
owns the remaining section-coverage gap.

Replay statistics using the isolated pinned screening environment, without audio,
model loading or network:

```sh
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py summarize
sha256sum --check benchmarks/classifier-feasibility-v3/previous.sha256
```

Ordinary Wilson intervals are nominal diagnostics. Primary precision lower bounds
are derived from adjusted exact TPR/FPR components at fixed reference prevalence;
unknown deployment prevalence, imperfect labels and training overlap remain limits.
A passing reference result permits only separate generated-domain validation
preparation. Both prior held-out sets and these new scores are now inspected;
none may select thresholds for a future confirmatory reuse.
