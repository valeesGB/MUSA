# Flamingo development checks

## State

Recorded TASK-019 development observations; no candidate adopted. Hosted
acceptance remains blocked; PR #46 remains draft and issue #36 open.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[versioned adapter/source audit](../design/judge-flamingo-development-v1.md),
[test matrix](../evaluation/judge-survey-v1.md),
[sanitized evidence](artifacts/flamingo-development-v1/results.json),
[PR #46](https://github.com/valeesGB/MUSA/pull/46).

## Question and inputs

Can Music Flamingo 2601, then Audio Flamingo 3, fit and produce strict pointwise
and pairwise judgments on the original development smoke inputs? Both A6000s
reported 49,140 MiB total and zero used at preflight; root disk had 1.1 TiB free.
Implementation starts from `cf8d991`; per-run source hashes record the working
revision during development. Each model uses GPU 0 alone, BF16/SDPA, batch one, no quantization. GPU 1 is not a
combined memory pool. Whole source/processed audio hashes, pool/protocol/prompt
identity and environment/source hashes are in receipts. Only `listen-01` and its
first two eligible opaque candidate IDs were used. No pilot/final inputs, human
agreement comparisons or paid calls. Raw outputs, including failures, stay intact.

## Environment and commands

The separate environment is `/home/giacolees/.cache/musa-flamingo-venv` (Python
3.12.14). Final packages are frozen in `requirements/flamingo.lock`; existing
Qwen environment and `requirements/judges.lock` were not changed.

```sh
uv venv --python 3.12 /home/giacolees/.cache/musa-flamingo-venv
uv pip sync --python /home/giacolees/.cache/musa-flamingo-venv/bin/python requirements/flamingo.lock
# Prefix all following uv run commands with:
# UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-flamingo-venv
uv run --no-sync python scripts/prepare_flamingo_judge.py --candidate music-flamingo-2601
uv run --no-sync python scripts/smoke_flamingo_judge.py \
  --candidate music-flamingo-2601 --pool output/judges/v1/pools/pool.json \
  --output output/judges/flamingo-development-v1/music-flamingo-2601-bridge --device cuda:0
uv run --no-sync python scripts/prepare_flamingo_judge.py --candidate audio-flamingo-3
uv run --no-sync python scripts/smoke_flamingo_judge.py \
  --candidate audio-flamingo-3 --pool output/judges/v1/pools/pool.json \
  --output output/judges/flamingo-development-v1/audio-flamingo-3 --device cuda:0
uv run --no-sync pytest -q tests/test_judge_flamingo.py tests/test_judge_local.py \
  tests/test_judge_runner.py tests/test_judge_configuration.py
# Existing Qwen environment, separately:
# UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv
uv run --no-sync pytest -q tests/test_judge_local.py tests/test_judge_runner.py \
  tests/test_judge_configuration.py tests/test_judge_structured.py \
  tests/test_judge_caption.py tests/test_judge_hosted.py
```

Preparation downloads only the pinned native inference weights/tokenizers,
configs/card/license; optional AF-Think and chat weights are excluded. The Music
Flamingo initial preparation used an equivalent broad allowlist; no optional
model subdirectory exists there. Frozen source bundles remain byte-identical.

## Observations

- Transformers 5.22.1 required upgrading Torch 2.5.1 to 2.6.0. The model could load,
  but LMFE 0.11.3's Transformers integration imports `PreTrainedTokenizerBase`
  from a location removed in Transformers 5. Native model import alone had
  initially been misleading because Torch 2.5.1 was disabled by Transformers.
- Transformers 5.6.0 has the same LMFE import incompatibility. Both failed
  development attempts are preserved in separate output directories and evidence;
  they are resource/runtime failures, not judgments. The original full package
  inventory is retained as [historical lock](artifacts/flamingo-development-v1/initial-transformers-5.22.lock).
  The final environment pins
  5.6.0 and uses a small equivalent bridge to LMFE's public core API. No vendor
  package or frozen Qwen integration was monkey-patched. The bridge has a token
  and EOS behavioral check, and upstream MIT attribution is retained.
- Music Flamingo pointwise with the bridge: 1,078 input tokens; 768 output tokens;
  50.253 s generation; 5.179 s load; 60.574 s total adapter latency;
  16,825,116,160 bytes peak allocated GPU memory (15.67 GiB). Output repeats
  comma-separated text inside evidence until the output budget truncates JSON.
  Result: `malformed_output`, no accepted judgment, one attempt. Grammar limits
  words separated by spaces, but does not impose a character/token bound on an
  evidence word; this observation exposes that existing limitation. No response
  repair, score extraction, prompt tuning or larger token budget was applied.
- Music Flamingo pairwise: `runtime_error` / `ValueError`, one attempt, no generated
  output. A processor-only diagnostic reproduces the exact cause:
  `Got 1 text but 2 audios; they must match 1:1.` Two clips in one conversation
  are unsupported by this native processor. No clip concatenation, separate-score
  preference synthesis or custom processor bypass was substituted.
- Audio Flamingo 3 pointwise: strict schema-valid `ok` judgment, 1,000 input
  tokens and 184 output tokens; 14.454 s generation, 5.017 s load, 24.454 s total
  adapter latency; 16,790,074,368 bytes peak allocated GPU memory (15.64 GiB).
  Pairwise failed with the same processor `ValueError`, one attempt and no output.
  A separate processor-only diagnostic reproduces the same exact 1:1 error.
  The overall smoke exits 1 because pairwise acceptance is unmet.
- Pairwise manifests retain the inherited `provider_attempted=true` runtime-entry
  flag; it does not establish that generation began. Processor-only diagnostics
  establish preprocessing rejection before generation.
- Each terminal manifest was immediately re-opened through the runner unchanged;
  no successful or failed terminal work was repeated by resume.

## Verification and limits

All 17 targeted tests pass in the isolated Flamingo environment (including four
new candidate/bridge tests); all 51 targeted Qwen, structured,
caption and hosted checks pass in the original judge environment. These cover
model/request binding, malformed and foreign output, missing/corrupt input,
timeout/retry accounting, interruption/resume and configuration invalidation.
`uv pip check`, frozen-bundle verification, artifact/raw-hash validation, local
Markdown links and `git diff --check` pass. The old upstream LMFE integration test is run in its supported original
environment; the Flamingo environment tests its explicit bridge instead.

GPU memory is PyTorch peak allocated memory for generation, including resident
weights, not total device-reserved memory or a whole-load maximum. The native
Music Flamingo top-level position configuration emits a length warning during
generation; no audio cropping or text truncation was applied. Successful loading
and plausible partial prose establish neither musical reliability nor schema
acceptance. TASK-020 remains responsible for reliability controls after working
adapters; current results do not authorize a pilot or final run.
