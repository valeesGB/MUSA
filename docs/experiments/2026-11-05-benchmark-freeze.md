# Benchmark freeze verification

## State

Recorded observations, 2026-11-05. Protocol acceptance only; no retrieval experiment.

## Related records

[TASK-010](../tasks/TASK-010-benchmark-protocol.md),
[protocol](../../benchmarks/v1/protocol.md), [evaluation](../evaluation/index.md).

## Question, environment and inputs

Does benchmark v1 have disjoint valid splits, category coverage and reproducible
frozen definitions before final evaluation? Base revision `259e46c` plus scoped
TASK-010 changes; Python 3.12.14 in the existing project virtual environment.
No audio/model/data input was modified or evaluated. The protocol refers to
adopted Query v1, CLAP v1, descriptors v1 and fsld-conservative-1 eligibility;
no new literature claims or measured musical judgments are introduced.

## Commands

From the branch worktree, with the existing environment:

```sh
export PYTHONPATH="$PWD/src"
/home/giacolees/Projects/musa/.venv/bin/python -m pytest tests -q
/home/giacolees/Projects/musa/.venv/bin/python scripts/validate_benchmark.py
git diff --check
```

## Outputs and observations

136 tests passed (one existing librosa short-input FFT warning). The validator
exits zero, verifies 14 requests per split and exactly two per required category.
Canonical Query payloads and IDs are disjoint. Tests reject invalid Query fields,
missing categories, category mismatches, split duplication and edited lock content;
ranking tests cover dense/RRF ties, no-text ID ordering and missing branch scores.
Metric tests cover unknown labels, empty/failed outcomes, fixed denominators and
nearest-rank p95. Benchmark SHA-256 is
`141431651e1ec983daa6b04e51416ca5a803b5bfbbd335fcbb490c158d4f6bf5`;
[freeze.json](../../benchmarks/v1/freeze.json) contains constituent hashes.
The lock was generated after protocol validation and before any final comparisons.

## Limits and next action

Manual diagnostic queries are not a representative user study. Runtime artifact
availability, BM25 artifact parameters and impossible-control zero-match checks
must be captured during TASK-011/012. Conditional annotation agreement is neither
independent annotation validation nor stylistic relevance. No latency or retrieval
score was measured. No LaTeX changed; no manuscript build required.
