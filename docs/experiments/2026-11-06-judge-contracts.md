# Judge contract synthetic verification

## State

Recorded implementation observations; synthetic data only, no model inference or
music-quality measurement.

## Updated

2026-11-06.

## Related records

[TASK-018](../tasks/TASK-018-judge-contracts.md),
[contract specification](../design/judge-contracts-v1.md),
[tests](../../tests/test_judge_contracts.py).

## Inputs and environment

Isolated `issue-35-judge-contracts` worktree from coordinator revision `762af38`.
Pydantic v2 contracts, existing project Python 3.12 environment invoked through uv.
Fixtures use opaque synthetic IDs, invented digest placeholders and a private
example path; no credentials or participant observations are included.

## Command and observations

Run from the worktree:

```sh
uv run --no-project /home/giacolees/Projects/musa/.venv/bin/python -m pytest tests/test_judge_contracts.py -q
git diff --check
```

The 28 tests pass. Coverage exercises all three families in pointwise/pairwise
modes, strict score/range rejection, source/caption identity consistency, unsupported
caption dimensions, foreign/swapped item rejection, forbidden metadata fields,
path-invariant payload/cache identity, behavior/presentation changes invalidating
cache, explicit missing-input no-score errors and attempt/manifest consistency.
Registered valid family fixtures and invalid score/leakage fixtures validate with
Pydantic. Schema files are generated from each public model's
`model_json_schema()` and serialized as indented JSON; regenerate after contract
changes. Cross-field validators remain necessary beyond JSON Schema.

An initial `uv run --no-sync pytest` in the empty worktree environment failed because
pytest was not installed there; a temporary minimal dependency run then lacked
numpy imported by the shared retrieval types. The command above uses the existing
complete project environment without changing it. No runtime adapter, provider,
atomic persistence, real interruption recovery or quality check is claimed here.
TASK-019 owns those checks. No LaTeX changed; `make thesis` is unnecessary.
