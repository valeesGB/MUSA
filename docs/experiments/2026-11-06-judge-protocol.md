# Judge protocol freeze verification

## State

Recorded software verification; no measured judge-quality evidence.

## Updated

2026-11-06.

## Related records

[TASK-016](../tasks/TASK-016-judge-protocol.md), [protocol](../evaluation/judge-protocol-v1.md), [experiment index](index.md).

## Question and reproducibility context

Protocol bundle introduced in implementation commit `06ed18b`, following source survey PR #42. Inputs: unchanged 25-query listening suite and frozen configurations; exact SHA-256 values are stored in protocol.json. No judge output was inspected before the freeze. One reviewing Sol subagent independently identified eight draft ambiguities, all resolved before hashing.

## Commands

```sh
uv run pytest -q tests/test_judge_protocol.py
git diff --check
sha256sum benchmarks/judges/v1/freeze.json
```

## Outputs and observations

Seven targeted tests pass: frozen hash validation, prompt mutation rejection, overlapping splits, missing denominator, caption capability, paid-call prohibition and deterministic selection identities. Synthetic walk-through: tie preference has no numeric imputation; five empty ranked slots give zero explicitly labeled utility lower bound and zero coverage; permanent errors remain counted, while expected corrupt controls use their own denominator. Bundle files and source hashes are committed.

## Interpretation and limits

These checks validate protocol integrity and rules, not model performance or musical correctness. Actual schema, pool and execution evidence belongs to subsequent tasks. Human agreement is pending; existing first-try session excluded by explicit user instruction.
