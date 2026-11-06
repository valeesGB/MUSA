# Judge reliability pilot under protocol v1.2

## State

Run in progress. No configuration has a go decision yet.

## Updated

2026-11-06.

## Related records

[TASK-020](../tasks/TASK-020-judge-pilot.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md),
[protocol v1.2](../evaluation/judge-protocol-v1.2.md),
[adapter acceptance](2026-11-06-hosted-judge-v1.2.md).

## Question and reproducibility context

Measure all frozen reliability gates before any final inference. Implementation revision `09fb9c8` (later changes record evidence only). Branch
`issue-37-judge-reliability` starts at PR #46 head
`c6d3fd4ef79ddb6f435443b826c958fd4bf3a4d8`; prerequisite PRs #42–#46 are
unmerged. This change targets main and carries those dependencies.

Use the existing `output/judges/v1/pools` byte-verified export: 42 unique eligible
pilot query/audio units and all 75 private ranked slots. Retrieval, split ownership,
rubric, prompt and threshold settings are unchanged. Every exported pool/artifact
hash is audited, without final inference or outcome inspection.

Configurations use the existing `requirements/judges.lock` runtime through
`UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv uv run --no-sync`.
All exact source/package/environment/model/protocol identities are stored in
`output/judges/v1.2/pilot/{local,captioner,caption,hosted}/config.json`.
Local Qwen2-Audio and independent Qwen captions plus Qwen2.5 text judging use
cuda:0; hosted Gemini 3.5 Flash-Lite uses minimal thinking. Seed 20261106,
greedy generation, 768 tokens, 120-second timeout, three bounded attempts.
Model loading is reported separately. Unknown hosted monetary cost stays null.

The existing exact-model private disabled-billing attestation is required before
hosted requests. Credentials/project/evidence paths remain uncommitted. Optional
Flamingo candidates remain excluded and other pending candidates deferred.

## Commands

From repository root, with the runtime environment above:

```sh
uv run --no-sync python scripts/configure_judge.py --family local_audio \
  --protocol benchmarks/judges/v1.2 --output output/judges/v1.2/pilot/local/config.json
uv run --no-sync python scripts/prepare_judge_pilot.py \
  --pool-dir output/judges/v1/pools --protocol benchmarks/judges/v1.2 \
  --config output/judges/v1.2/pilot/local/config.json \
  --output output/judges/v1.2/pilot/local/plan.json
uv run --no-sync python scripts/run_judges.py \
  --protocol benchmarks/judges/v1.2 --plan output/judges/v1.2/pilot/local/plan.json \
  --config output/judges/v1.2/pilot/local/config.json \
  --output-dir output/judges/v1.2/pilot/local/runs --max-new 1
# Repeat without --max-new to resume, preserving the completed presentation.
uv run --no-sync python scripts/summarize_judge_pilot.py \
  --plan output/judges/v1.2/pilot/local/plan.json \
  --config output/judges/v1.2/pilot/local/config.json \
  --output-dir output/judges/v1.2/pilot/local/runs \
  --summary output/judges/v1.2/pilot/local/summary.json \
  --receipt output/judges/v1.2/pilot/local/receipt.json
```

For captions, configure `local_audio --caption-generation`, generate with
`generate_judge_captions.py --split pilot --config .../captioner/config.json
--pool output/judges/v1/pools/pool.json --audio-root output/judges/v1/pools
--protocol benchmarks/judges/v1.2 --output .../captioner`, then prepare a
`caption_text` configuration and plan with `--captions .../captioner/captions.json`.
Caption failures remain scheduled. For hosted, configure `hosted_audio --device cpu`,
pass `--zero-charge-evidence /home/giacolees/.config/musa/hosted-zero-charge-evidence-v1.2.json` using `uv run --no-sync --env-file .env` to bind the existing exact-model evidence,
and run with `uv run --no-sync --env-file .env` and `--device cpu`.

## Outputs and observations

TODO: Final measured gates, sanitized artifact and independent recomputation.
73 focused judging checks pass, including ten study checks; exact reversal, failed caption raw-usage preservation, raw-response recomputation, receipt tampering and final isolation are covered. A sandbox preflight could not write the existing
librosa/Numba cache and produced input failures before inference; its plan is
preserved in `local-sandbox-preflight`. Early implementation/interrupt development
runs remain in `local-development-first`, `local-interruption-development` and `local-order-identity-development`, `local-silence-cache-development` and `captioner-silence-cache-development`. Deterministic code review caught the need to preserve opaque candidate IDs across exact reversal; the corrected planner was refrozen before the complete pilot.
They are excluded from pilot decisions. A later cache audit found silence units sharing a query could reuse a generation; the planner now binds each silence trial to its selected real unit and both planning and analysis reject any duplicate generation cache key. Synthetic end-to-end checks require one actual generation/manifest for every scheduled request. All affected families/configurations are refrozen and rerun; no prompt, decoding or threshold settings were tuned. The complete frozen pilot starts only
with the finalized implementation/configurations; no settings were tuned on outputs.

## Interpretation and limits

Zero usable human observations; the excluded first-try session was not read and
no human data collected. No human agreement, independent musical ground truth or
retrieval-quality claim follows from these controls. TASK-021 is outside scope.
Any measured failure requires a separately versioned remediation and fresh pilot;
resource unavailability remains pending.
