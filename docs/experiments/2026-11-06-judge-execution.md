# Judge execution implementation and acceptance gaps

## State

Recorded implementation verification and bounded development observations.
TASK-019 is blocked on real schema-valid local/caption judgments and verified
free-only hosted access. No pilot, final study or human agreement is claimed.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[local smoke](2026-11-06-local-judge-smoke.md),
[caption smoke](2026-11-06-caption-adapter-smoke.md),
[artifact inventory](artifacts/judge-execution-v1/smoke-inventory.json),
[runner](../../src/musa/judging/runner.py), [experiment index](index.md).

## Question and reproducibility context

The implementation follows the frozen protocol and contract PRs #43/#44, with
blinded development inputs from pool PR #45. Branch `issue-36-judge-execution`
contains the exact sources and `requirements/judges.lock`. Actual local model
revisions, software/source/lock hashes, timings and memory observations belong
to the two linked smoke records and their saved manifests. Those earlier source
snapshots are identified separately from the final integrated implementation.

## Commands

From the repository root:

```sh
uv run pytest -q tests/test_judge_configuration.py tests/test_judge_runner.py \
  tests/test_judge_local.py tests/test_judge_hosted.py tests/test_judge_caption.py
uv run python scripts/run_judges.py --help
uv run python scripts/generate_judge_captions.py --help
git diff --check
```

Model setup uses a separate environment; preserve the retrieval environment:

```sh
uv venv --python 3.12 .venv-judges
uv pip sync --python .venv-judges/bin/python requirements/judges.lock
UV_PROJECT_ENVIRONMENT="$PWD/.venv-judges" uv run --no-sync \
  python scripts/configure_judge.py --family local_audio --device cuda:0 \
  --output output/judges/v1/local-config.json
```

The isolated environment used for the measured smoke runs is
`/home/giacolees/.cache/musa-judge-venv`; weights are in the persistent HF cache.
The lock pins the software; model files are separate public pinned snapshots.
Use the local smoke command in its owning note. Generate a new configuration
from the actual runtime after integration changes; never relabel historical
source/configuration hashes as the current implementation.

The hosted access probe on 2026-11-06 constructed a development ExecutionInput
with `prepare_audio`, `build_config('hosted_audio', protocol_directory)` and
`Runner(...).run(execution, config, GeminiAdapter())`. This configuration supplied
no zero-charge evidence. The adapter reported `unavailable_credentials` with
`provider_attempted=false`. It could not issue an inference request. The saved
probe is `output/judges/v1/hosted-access-probe/`; it is access evidence only.

## Outputs and observations

- 39 focused tests pass. They cover successful response parsing using synthetic
  outputs, malformed/range/identity/duplicate-key rejection, missing/corrupt audio,
  bounded timeout/rate-limit retries, unavailable credentials, locks, cache tamper,
  interruption/resume and behavior/source/package/device cache invalidation.
- Local real pointwise and pairwise smoke: two malformed judgments, no ratings.
- Caption smoke: one development audio and synthetic silence were captioned;
  the silence caption hallucinated instruments. The subsequent text judgment
  failed strict validation. No prompt change or output repair was made.
- Hosted real inference remains unavailable. The actual access probe made zero
  provider attempts; sixteen offline HTTP tests exercise transport behavior only.
- The inventory validates four preserved result envelopes and records their exact
  file/raw-response hashes, latency and usage. Complete attempt manifests remain in runtime directories; sanitized
  [malformed real responses](artifacts/judge-execution-v1/malformed-responses.json)
  are preserved in Git and independently fail the strict schema (three responses).
  No audio, weights or participant data are committed.
- Processed audio uses a deterministic minimal float WAV envelope. libsndfile's
  original FLOAT writer inserted a timestamped PEAK chunk; the corrected writer
  removes that source of hash drift. No crop or amplitude normalization is applied.
- Both runner and caption CLI reject stale supplied runtime configurations before
  inference/cache reuse. Caption generation retains independent prompt/model/input
  identity, atomic state and bounded explicit interrupted retries.

## Interpretation and limits

Implementation fault checks pass, but the real schema-valid smoke criterion is
unmet for all three families. Development failures are not pilot reliability
estimates or empirical go/no-go decisions. No paid API request, final judgment,
human-data collection or repair of a model judgment was performed. TASK-020 plan
and analysis work in other worktrees is intentionally outside this delivery.
Final-study CLI paths remain gated and require TASK-020's receipt implementation.
Future remediation must preserve these failures and use separately versioned
settings as required by the frozen protocol. No LaTeX changed.
