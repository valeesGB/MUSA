# Judge reliability pilot under protocol v1.2

## State

Local and caption/text pilots complete: independently verified no-go decisions. The initial hosted attempt is pending after bounded HTTP 429 failures; its remaining trials are resuming with pacing. A fresh hosted configuration records a ten-second pacing floor and execution CLI identity; no quality settings or thresholds change.

## Updated

2026-11-06.

## Related records

[TASK-020](../tasks/TASK-020-judge-pilot.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md),
[protocol v1.2](../evaluation/judge-protocol-v1.2.md),
[adapter acceptance](2026-11-06-hosted-judge-v1.2.md).

## Question and reproducibility context

Measure all frozen reliability gates before any final inference. Final source freeze `a540056` (initial implementation `09fb9c8`; later documentation/evidence changes do not affect runtime source identities). Branch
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

Caption preparation uses the same runtime, before any text judge generation:

```sh
uv run --no-sync python scripts/configure_judge.py --family local_audio \
  --caption-generation --protocol benchmarks/judges/v1.2 \
  --output output/judges/v1.2/pilot/captioner/config.json
uv run --no-sync python scripts/generate_judge_captions.py --split pilot \
  --config output/judges/v1.2/pilot/captioner/config.json \
  --pool output/judges/v1/pools/pool.json --audio-root output/judges/v1/pools \
  --protocol benchmarks/judges/v1.2 --output output/judges/v1.2/pilot/captioner
uv run --no-sync python scripts/configure_judge.py --family caption_text \
  --protocol benchmarks/judges/v1.2 --output output/judges/v1.2/pilot/caption/config.json
uv run --no-sync python scripts/prepare_judge_pilot.py \
  --pool-dir output/judges/v1/pools --protocol benchmarks/judges/v1.2 \
  --config output/judges/v1.2/pilot/caption/config.json \
  --captions output/judges/v1.2/pilot/captioner/captions.json \
  --output output/judges/v1.2/pilot/caption/plan.json
```

Then use the same run/restart/summary commands as local, substituting `caption`
for `local`. Freeze all four configurations before beginning the sequential run;
freeze the caption plan after generating its independent captions. Failed
captions remain scheduled and retain raw attempts and observed usage.

Hosted configuration/preparation (same original private attestation, no account
changes or new billing assertion):

```sh
uv run --no-sync --env-file .env python scripts/configure_judge.py \
  --family hosted_audio --device cpu --protocol benchmarks/judges/v1.2 \
  --zero-charge-evidence /home/giacolees/.config/musa/hosted-zero-charge-evidence-v1.2.json \
  --output output/judges/v1.2/pilot/hosted/config.json
uv run --no-sync python scripts/prepare_judge_pilot.py --device cpu \
  --pool-dir output/judges/v1/pools --protocol benchmarks/judges/v1.2 \
  --config output/judges/v1.2/pilot/hosted/config.json \
  --output output/judges/v1.2/pilot/hosted/plan.json
```

Use the same run/restart/summary commands, substituting `hosted` for `local`.
Hosted `run_judges.py` additionally needs `uv run --no-sync --env-file .env` and
`--device cpu`. Run local, then caption generation/text judging, then hosted;
never run families concurrently. Configurations/plans reject stale identities.

For each family directory, independently verify and export the completed run:

```sh
uv run --no-sync python scripts/verify_judge_pilot.py output/judges/v1.2/pilot/local
uv run --no-sync python scripts/export_judge_pilot.py output/judges/v1.2/pilot/local \
  --output docs/experiments/artifacts/judge-reliability-pilot-v1.2/local.json
uv run --no-sync python scripts/verify_judge_pilot.py \
  docs/experiments/artifacts/judge-reliability-pilot-v1.2/local.json --artifact
```

The export removes project identifiers and runtime paths, retaining original
config/plan/manifest/receipt hashes, requests, raw responses and caption provenance.
It is analysis evidence, not an executable private go receipt. Exact receipt
validation replays the original saved pilot evidence. Verification uses a writable
Numba cache (`NUMBA_CACHE_DIR=/tmp/musa-numba`) when sandboxed.

## Outputs and observations

Local completion: 102/102 distinct judge presentations, zero missing work and
zero terminal errors. Independent verification reparsed all 102 raw responses and
recomputed all nine applicable gates. No-go: order 0/10, identity 0/10,
real-over-silence 6/10 and silence 0/10. Coverage 42/42, errors 0/42, repeats
10/10, corruption 2/2 and leakage 20/20 pass. Caption verbosity is not applicable.
[Sanitized local evidence](artifacts/judge-reliability-pilot-v1.2/local.json).

Caption/text completion: 112/112 distinct presentations and 43 independently
generated captions, zero caption failures or missing work. Both original-run and
offline sanitized-bundle verification reparse all 112 raw responses and reproduce
all ten gates. No-go: coverage 10/42, repeats 4/10, order 3/10 and mismatch 1/10.
[Sanitized caption evidence](artifacts/judge-reliability-pilot-v1.2/caption.json).

Hosted resource recovery: the initial unpaced attempt encountered HTTP 429. Each
trial retains its original maximum of three attempts; no failed terminal entry is
reset. The user explicitly requested continued work. Remaining presentations resume
at ten-second gaps, with the interrupted presentation using its remaining attempt
budget. Its resource failures keep that attempt pending, regardless of quality
counters. A separate fresh pilot uses a new configuration hash with
`minimum_request_interval_seconds=10` and `execution_cli_sha256`; CLI validates
its own hash and persists a pacing clock across restarts. Same protocol v1.2,
model/revision, prompts, decoding, pool, controls and thresholds. This changes
operational availability handling only; no quality outcome motivates a prompt or
threshold change. Preserve both attempts and report them independently.

TODO: Final hosted measured gates and aggregate comparison.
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
