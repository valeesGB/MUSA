# TASK-058 · Rank, report, and replay controlled synthetic retrieval

| Field | Value |
| --- | --- |
| ID | TASK-058 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | blocked |
| Created | 2026-11-21 |
| Updated | 2026-11-21 |
| Dependencies | TASK-057 |

## Objective

Smoke-test CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS on RM-007 development audio,
publish full rankings and raw scores on the 250-clip held-out catalog alongside
seeded random and exact-label references, and verify artifact-only replay of
all metrics, denominators, and plots without rerunning inference (RM-007
Milestone 3).

## Prerequisites and constraints

- Audited 375-clip corpus and cleared eligibility gates from
  [TASK-057](TASK-057-controlled-synthetic-corpus.md).
- Reuse pinned RM-005/RM-006 retrieval adapters (`CLAP`, `MuQ-MuLan Large`,
  `CLaMP 3 SAAS`) with candidate-ID tie breaking and explicit realism scope
  disclaimer.

## Implementation steps

1. Smoke-test all three models on RM-007 development clips and queries.
2. Rank all 250 held-out clips for all 125 canonical queries across the three
   models and two reference methods (`random`, `metadata`).
3. Compute Hit@1/5/10, Recall@1/5/10, Precision@k, correct counts, complete-ranking
   AP, k-sweep plots (cutoffs 1, 5, 10 marked), matched-profile effect-only AP
   (10 candidates), per-effect summaries, same-seed win/tie/loss counts, and
   paired model differences; verify artifact-only replay without inference.

## Deliverables

- Ranking, metric replay, and plotting scripts plus hand-ranked unit fixtures.
- Published checksummed rankings, figures, and dated experiment report.

## Acceptance criteria

- [ ] Development smoke tests pass for CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS.
- [ ] Full rankings and scores for all 125 queries over all 250 held-out clips are published with candidate-ID tie breaking.
- [ ] Saved rankings reproduce every reported metric, denominator, and plot without rerunning model inference, with explicit recipe-defined relevance limits.

## Verification evidence

- Software verification completed on `2026-11-21`:
  - Implemented [controlled_synthetic_metrics.py](../../src/musa/generated/controlled_synthetic_metrics.py), [evaluate_controlled_synthetic.py](../../scripts/evaluate_controlled_synthetic.py), [plot_controlled_synthetic_top_k.py](../../scripts/plot_controlled_synthetic_top_k.py), and [test_controlled_synthetic_metrics.py](../../tests/test_controlled_synthetic_metrics.py).
  - `uv run --no-sync pytest tests/test_controlled_synthetic_metrics.py -v` — 2/2 passed (hand-ranked Hit@1/5/10, Recall@1/5/10, Precision@k, complete-ranking AP, 10-candidate effect-only AP, same-seed win/tie/loss, paired differences, and full 125-query × 250-clip artifact-only replay + depth-curve verification on the published TASK-057 corpus).
  - Verified real `random` (`Hit@1=0.00%`, `Hit@5=4.80%`, `Hit@10=12.80%`, `Full AP=3.00%`, `Effect-only AP=39.17%`) and `metadata` (`Hit@1/5/10=100.00%`, `Recall@1=50.00%`, `Recall@5/10=100.00%`, `Full AP=100.00%`, `Effect-only AP=100.00%`) reference rankings via `--run-references`.
- Pending GPU execution evidence: dev smoke tests and held-out rankings for **CLAP**, **MuQ-MuLan Large**, and **CLaMP 3 SAAS**, plus published `docs/experiments/artifacts/controlled-synthetic-v1-retrieval/`, depth plot, and dated experiment report.
- Tracking: [Issue #116](https://github.com/valeesGB/MUSA/issues/116) · [PR #135](https://github.com/valeesGB/MUSA/pull/135) (open against `dev/rm-007-task-057-corpus`, branch `dev/rm-007-task-058-retrieval`).

## Blockers and next action

- **Blockers:** This macOS machine has no CUDA GPU and no local pinned model checkpoints (`data/models/clap/`, `data/models/rm005/`) or model venvs (`.venv-clap`, `.venv-rm005-mulan`, `.venv-rm005-clamp3`).
- **Unblocking action (on the RTX A6000 workstation):**

```sh
root=data/generated/controlled-synthetic-v1
out=docs/experiments/artifacts/controlled-synthetic-v1-retrieval
uv run --no-sync python -m scripts.render_controlled_synthetic_corpus "$root" --render --write-audit

for model in clap mulan clamp3; do
  runtime=".venv-rm005-$model"
  if [ "$model" = clap ]; then runtime=.venv-clap; fi
  CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
    CUBLAS_WORKSPACE_CONFIG=:4096:8 UV_PROJECT_ENVIRONMENT="$runtime" \
    timeout 3600 uv run --no-sync python -m scripts.evaluate_controlled_synthetic \
      "$root" "$out" --run "$model"
done

uv run --no-sync python -m scripts.evaluate_controlled_synthetic "$root" "$out" --write-report
uv run --no-sync python -m scripts.evaluate_controlled_synthetic \
  docs/experiments/artifacts/controlled-synthetic-v1-corpus "$out"
uv run --no-sync --with 'matplotlib==3.10.7' python -m scripts.plot_controlled_synthetic_top_k \
  docs/experiments/artifacts/controlled-synthetic-v1-corpus "$out" "$out/top-k.png"
```

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-057](TASK-057-controlled-synthetic-corpus.md),
[Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered TASK-058.
