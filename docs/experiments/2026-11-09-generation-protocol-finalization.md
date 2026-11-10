# Generated-audio protocol v1 freeze verification

## State

Recorded protocol/software checks. TASK-028 protocol readiness is complete;
generated-audio validation and independent annotation resources remain pending.
Supersedes the draft's open freeze gates, not its historical observations.

## Updated

2026-11-09.

## Related records

[TASK-028](../tasks/TASK-028-synthetic-protocol.md),
[frozen protocol](../evaluation/generated-audio-protocol-v1.md),
[freeze receipt](../../benchmarks/generated-v1/freeze.json),
[draft checks](2026-11-09-generation-protocol-draft.md), [experiment index](index.md).

## Question and reproducibility context

The user requested finalization after the concrete 48-attempt proposal and the
option to defer unconfirmed annotation resources were presented. Freeze the proposed
tempos/timbres/seeds/duration and reporting conventions, with the resource addendum
required before annotation acquisition in TASK-035/037. No annotator is presumed.
Branch `issue-58-generation-protocol`, finalization changes after `9238d70`;
Python 3.12 in the existing uv environment. No generator or new dependency selected.

## Commands

From repository root:

```sh
uv run python scripts/validate_generated_plan.py
uv run pytest -q
git diff --check
```

Manual negative checks called `validate` on temporary plan/receipt copies: boolean
seed, unsupported role, duplicate attempt, missing attempt, reversed order, changed
protocol checksum, and changed plan bytes (added newline). All seven raised
ValueError. Source files remained unchanged. Local Markdown targets in changed
notes were checked against the filesystem.

## Outputs and observations

- Valid inventory: frozen, 48 attempts, 12 per role, 24 families, 480 requested
  audio seconds. No replacement quotas or hidden extra attempts.
- Exact plan SHA-256:
  `9bdf11f03a6161dd811e172d73098f3cbe537d970370235606b7e439b72cf81d`.
- Exact protocol SHA-256:
  `65eae1563ca032e9ab051d6a581f69c53819c7a48c17a8a362d1c3dc8e1442ed`.
- Validator checks both byte hashes against the committed freeze receipt.
- Full suite: 189 passed, two existing warnings (Starlette/httpx deprecation and
  short-input librosa FFT). Diff and local Markdown-target checks pass.

## Interpretation and limits

TASK-028's protocol criteria are satisfied with explicit annotation-resource
deferral. This enables TASK-029 contracts, not independent validation acceptance.
TASK-030 must pin a compatible generator before execution. TASK-035/037 require
an annotation-resource/review addendum before acquisition. Unavailable resources
mean unresolved semantic labels, zero independent coverage, null validation
receipts and `not_assessed` metrics; M5/M6 remain incomplete. No generated audio,
collected annotations, model-quality result or production promotion is claimed.
No manuscript files changed; no LaTeX build was required.
