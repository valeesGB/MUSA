# Local Qwen2-Audio development smoke

## State

Recorded observations: model execution succeeds, but both frozen-schema judgments
fail strict parsing. This is not successful schema-valid adapter acceptance and
supplies no music relevance ratings. No prompt or decoding setting was changed
in response to these outputs; no pilot or final judgment was executed.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[local implementation](../design/judge-local-execution.md),
[sanitized receipt](artifacts/local-judge-smoke/receipt.json),
[RM-002](../roadmaps/RM-002-audio-language-judges.md), [experiment index](index.md).

## Question and reproducibility context

Can the pinned local model execute bounded pointwise and pairwise requests using
the frozen protocol, returning a valid strict judgment without repairs?

- Date: 2026-11-06. Working tree based on `04acf54` with this local adapter/script,
  copied shared runtime/configuration and deterministic runner implementation from
  the concurrent TASK-019 work. The receipt records each exact source file hash,
  combined implementation fingerprint and the tested package-lock SHA-256.
- Model: `Qwen/Qwen2-Audio-7B-Instruct`, immutable revision
  `0a095220c30b7b31434169c3086508ef3ea5bf0a`, loaded from persistent HF cache;
  `local_files_only=True`, `trust_remote_code=False`, BF16, CUDA device 1.
- Environment: `/home/giacolees/.cache/musa-judge-venv`, Python 3.12.14,
  PyTorch 2.5.1, Transformers 4.51.3, accelerate 1.15.0, librosa 0.11.0,
  NumPy 2.5.4, soundfile 0.14.0. Full package lock SHA-256
  `b5fd4be6c100dd412ee9a009efdc62fb470520b4271faec2e72a73c5c629976b`.
- Frozen protocol raw SHA-256
  `c968505f1eb99cbe08b480e178e215dacf167f1a148e51cc9213b64a71622eaa`;
  prompt raw SHA-256
  `f2894c6f31e6731ae5abef7f7919354ad48a52ca9adea4492dd03c968631c68b`.
- Input: canonical pool SHA-256
  `7f365b63fdb05c948ae05c4bcb3fad83db06ae19ba4013b9a23c922631c166c9`.
  First frozen development query `listen-01`; first two eligible opaque candidate
  IDs sorted ascending. No system/rank or canonical filename reached the model.
- Common preparation: verified original bytes, whole-loop arithmetic channel mean,
  16 kHz soxr_hq resampling, deterministic minimal IEEE-float WAV output; >30s
  rejected. Raw and processed hashes are in the receipt.
- Decoding: greedy `do_sample=false`, maximum 768 new tokens, seed 20261106,
  120-second per-generation deadline. Permanent malformed output is not retried.

## Commands

Working directory `/tmp/musa-local-adapter`:

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv \
  uv run --no-sync python scripts/smoke_local_judge.py \
  --pool /home/giacolees/Projects/musa/output/judges/v1/pools/pool.json \
  --protocol-dir /home/giacolees/Projects/musa/benchmarks/judges/v1 \
  --output /home/giacolees/Projects/musa/output/judges/v1/local-development-smoke \
  --device cuda:1
```

Repeat the identical command for cache/resume verification: retained failed
manifests must not create another inference attempt. Targeted tests:

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/Projects/musa/.venv \
  uv run --no-sync pytest tests/test_judge_local.py -q
git diff --check
```

## Outputs and observations

Runtime manifests and complete raw outputs remain under
`output/judges/v1/local-development-smoke/runs/`; the Git receipt contains only
opaque identities, hashes, configuration, status and resource measurements.
No credentials, participants or human observations were accessed.

| Request | Outcome | Input/output tokens | Generation time | Peak allocated VRAM |
| --- | --- | --- | --- | --- |
| Pointwise | `malformed_output`, one attempt, no scores | 1,008 / 768 | 23.099 s | 17,754,467,328 bytes |
| Pairwise | `malformed_output`, one attempt, no scores | 1,200 / 160 | 4.922 s | 17,849,103,872 bytes |

Model load took 4.349 seconds. Total adapter-attempt latency was 29.743 seconds
for pointwise and 4.947 seconds for pairwise. Latency includes adapter work;
allocated VRAM is PyTorch's peak, not total process-reserved/device memory.

Pointwise output uses single-quoted pseudo-JSON, invents additional candidate IDs
and caption fields, and reaches the output-token limit. Pairwise output also uses
single quotes and caption fields instead of required rating dimensions, and gives
`not_applicable` preference for pairwise mode. Both fail JSON parsing immediately;
these additional structural faults are descriptive inspection, not repaired
judgments. Raw outputs are retained exactly and bound by SHA-256. No invalid
output is coerced into a score.

The runtime reports no deadline exceedance. Warnings concern SDPA/sliding-window
support, a future audio-processor argument deprecation and ignored sampling
parameters inherited from the model generation configuration; actual decoding
passes `do_sample=False`. No paid endpoint or provider was invoked; hardware,
power and researcher cost remain unmeasured.

Four targeted tests pass: valid strict output/opaque prompt, malformed and
identity/range/boolean/duplicate-key rejection with raw retention, stale processed
input rejection without inference, explicit timeout handling, and structured
missing-resource/OOM handling.

## Interpretation and limits

This run confirms that the checkpoint loads and performs short single-/two-audio
inference on one A6000 within the recorded memory footprint. It does not meet the
schema-valid smoke requirement and does not validate semantic match, musical fit,
production usability or human agreement. Two development requests cannot estimate
general failure rates. The model's failure under this exact frozen configuration
must remain visible; repairs or outcome-driven prompt changes would invalidate
this evidence rather than make these requests pass. Any future configuration or
protocol revision needs separately identified development work and a fresh pilot
before final inference.
