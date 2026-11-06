# Hosted adapter acceptance under v1.2

## State

Recorded development acceptance. TASK-019's hosted family gate is met; no
pilot/final judgments or musical-reliability claim.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[v1.2 amendment](../evaluation/judge-protocol-v1.2.md),
[sanitized evidence](artifacts/judge-hosted-smoke-v1.2/results.json),
[historical failures and diagnostics](2026-11-06-hosted-judge-smoke.md),
[PR #46](https://github.com/valeesGB/MUSA/pull/46).

## Inputs and environment

Based on commit `4d1c797`; exact working source/package hashes are in the artifact.
Existing isolated `/home/giacolees/.cache/musa-judge-venv`, Python 3.12 and unchanged
`requirements/judges.lock`. Gemini `gemini-3.5-flash-lite`, minimal thinking,
temperature zero, 768 output tokens, 120-second timeout and three-attempt maximum.
Use unchanged v1.1 prompt bytes, rubric and first development query `listen-01`;
first one/two eligible opaque candidates in sorted ID order. Whole verified mono
16 kHz audio is preserved. Pool/protocol/prompt/source/audio hashes are recorded.

Original private project-wide evidence records user confirmation of Free tier
and disabled billing. A separate model-bound derivative retains the original
attestation and parent hash for the same project. No account setting changed;
this is neither an automated account audit nor a new user verification. Both
private evidence and credentials remain outside Git. No paid calls authorized.

## Command

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv \
  uv run --no-sync --env-file .env python scripts/smoke_hosted_judge.py \
  --protocol-dir benchmarks/judges/v1.2 \
  --pool output/judges/v1/pools/pool.json \
  --output output/judges/v1.2/hosted-development-smoke \
  --evidence /home/giacolees/.config/musa/hosted-zero-charge-evidence-v1.2.json
```

Use explicit `--protocol benchmarks/judges/v1.2` with `configure_judge.py` and
`run_judges.py` for this replacement. Older bundle defaults retain historical
identities. Raw private manifests/receipt remain in the output directory; the
artifact removes project/path fields while retaining the full private config
hash, evidence hash, requests, audio hashes, unmodified outputs and usage.

## Observations

| Mode | HTTP / finish | Attempts | Adapter latency | Input/output tokens | Result |
| --- | --- | --- | --- | --- | --- |
| Pointwise | 200 / STOP | 1 | 1.569 s | 1,021 / 175 | Strict schema-valid `ok` |
| Pairwise | 200 / STOP | 1 | 2.263 s | 1,220 / 272 | Strict schema-valid `ok` |

Both responses report `modelVersion=gemini-3.5-flash-lite`. Output parsing validates
exact request/presentation/family/mode and candidate order; no output repair or
score synthesis. Reopening each terminal manifest through the runner returned
identical state with no further provider call. Script exit code zero. Original
Gemini 3.8 503/timeout and Flamingo failures are preserved.

## Verification and limits

63 targeted hosted/configuration/runner/local/caption/structured/protocol checks
pass in the original judge environment, including replacement endpoint/thinking,
model-bound evidence rejection, revision/no-fallback guards and unchanged protocol
controls/prompts. The existing offline suite covers malformed/corrupt/missing
input, timeout/rate-limit retry bounds, interruption/resume and stale-cache rejection.

Successful formatting and plausible judgments do not establish musical reliability
or human agreement. No provider cost receipt exists; no-charge access is gated by
the original disabled-billing attestation. No pilot/final study or human collection
ran. TASK-020 remains separate. No LaTeX changed.
