# Judge reliability pilot under protocol v1.2

## State

Recorded observations; frozen pilot complete with an empty eligible shortlist and
no-go for final inference. Local/caption configurations have measured no-go
results. Both hosted attempts remain operationally pending, not measured no-go
classifications, under the frozen resource-availability rule. All scheduled trials
have terminal records; no configuration has a go receipt.

## Updated

2026-11-06.

## Related records

[TASK-020](../tasks/TASK-020-judge-pilot.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md),
[protocol v1.2](../evaluation/judge-protocol-v1.2.md),
[adapter acceptance](2026-11-06-hosted-judge-v1.2.md),
[PR #47](https://github.com/valeesGB/MUSA/pull/47),
[complete generated tables](artifacts/judge-reliability-pilot-v1.2/summary.md).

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

### Hosted paced configuration

After preserving the initial pending attempt, configure a fresh pilot:

```sh
uv run --no-sync --env-file .env python scripts/configure_judge.py \
  --family hosted_audio --device cpu --protocol benchmarks/judges/v1.2 \
  --zero-charge-evidence /home/giacolees/.config/musa/hosted-zero-charge-evidence-v1.2.json \
  --minimum-request-interval-seconds 10 \
  --output output/judges/v1.2/pilot/hosted-paced/config.json
uv run --no-sync python scripts/prepare_judge_pilot.py --device cpu \
  --pool-dir output/judges/v1/pools --protocol benchmarks/judges/v1.2 \
  --config output/judges/v1.2/pilot/hosted-paced/config.json \
  --output output/judges/v1.2/pilot/hosted-paced/plan.json
```

Use the same hosted first-presentation/restart/full-run/summary commands with
`hosted-paced` in place of `hosted`. Pacing is a floor enforced from configuration,
not a caller preference; its clock persists across process restarts. The source
modules remain frozen at `a540056`; the execution CLI is bound independently by
its recorded SHA-256 at `ba5c762`. Original retry budgets and terminal manifests
are never reset. The new configuration invalidates caches and reruns all 102
presentations. This is one resource-recovery attempt, not iterative quality tuning.

## Outputs and observations

The [generated report](artifacts/judge-reliability-pilot-v1.2/summary.md) contains
every numerator, denominator, unrounded comparison threshold/result, exact
configuration/plan/protocol/pool hashes, latency, loading, usage, costs and coverage.
Regenerate it without private account fields:

```sh
uv run --no-sync python scripts/report_judge_pilot.py \
  docs/experiments/artifacts/judge-reliability-pilot-v1.2/local.json \
  docs/experiments/artifacts/judge-reliability-pilot-v1.2/caption.json \
  docs/experiments/artifacts/judge-reliability-pilot-v1.2/hosted-initial.json \
  docs/experiments/artifacts/judge-reliability-pilot-v1.2/hosted-paced.json \
  --output docs/experiments/artifacts/judge-reliability-pilot-v1.2/summary.md
```

- **Local — no-go:** 102/102 distinct presentations, zero errors/missing work.
  Order 0/10, identity 0/10, real-over-silence 6/10 and silence 0/10 fail.
  All 42 ordinary scores are 3; all 40 pairwise outputs prefer first. Repeat
  stability alone does not demonstrate usefulness.
- **Caption/text — no-go:** 112/112 distinct presentations, 43 independent captions,
  zero generation failures/missing work. Coverage 10/42, repeats 4/10, order 3/10
  and mismatch 1/10 fail. Identity and verbosity each pass at 9/10. There are 47
  overall abstentions; complete caption records/provenance are retained.
- **Hosted initial — pending:** all 102 presentations have terminal records, 84
  successful and 18 failed. Terminal failures: ten rate limits, two server errors,
  six malformed responses. The interrupted presentation resumed within its original
  three-attempt budget; one reserved attempt has unknown provider/usage accounting.
  All exhausted terminal budgets remain unchanged. Initial interruption summary/
  receipt snapshots remain in `hosted/quota-interruption-{summary,receipt}.json`.
- **Hosted paced — pending:** a fresh exact configuration reran all 102
  presentations: 94 successful, eight failed (one server error and seven malformed
  responses), no missing work or terminal 429. Coverage 40/42, ordinary errors
  2/42, repeat stability 9/10 and identity 9/10 pass their numeric gates; order
  4/10, mismatch 4/10 and silence 5/10 fail. Resource failures retain precedence
  in the overall pending decision; do not relabel this a measured hosted no-go.
  Every HTTP-200 response reports `gemini-3.5-flash-lite`; underlying provider
  weight/version drift cannot be independently audited.

All four configurations pass corruption 2/2 and leakage 20/20, with zero provider
attempts for those checks. Each has exactly ten repeat units and ten order pairs,
meeting both minimum-ten requirements. No threshold is compared after rounding.
All 75 ranked slots are retained: 44 ready memberships (42 units), 12 empty,
16 over-limit and three overlap-withheld. Original pool artifact/audio hashes,
source query/configuration hashes and disjoint split ownership are unchanged.
The hosted recovery changes only pacing and CLI identity; all 102 inference
inputs match the initial hosted plan after removing runtime locators.

### Verification

```sh
NUMBA_CACHE_DIR=/tmp/musa-numba uv run --no-sync pytest \
  tests/test_judge_study.py tests/test_judge_runner.py \
  tests/test_judge_configuration.py tests/test_judge_caption.py \
  tests/test_judge_hosted.py tests/test_judge_local.py \
  tests/test_judge_structured.py tests/test_judge_protocol.py -q
```

74 focused checks pass, including eleven study checks: deterministic selection
independent of pool serialization, unique generation keys, exact reversal with
stable opaque IDs, identical-input handling, caption failures/verbosity provenance,
leakage rejection, exact threshold boundaries, receipt tampering, interruption/
resume, final isolation and execution pacing/CLI identity. Real first-presentation
process restart reused completed work; ten repeats per configuration were separate
generations. The pacing clock persisted across hosted process restart.

Independent verification of both original saved runs and sanitized bundles
reparsed 392 schema-valid raw responses, confirmed all 13 malformed responses fail
the strict contract, and recounted all 37 applicable gate comparisons. All four
actual non-go receipts reject final inference before any provider call. Credentials,
project identifier and runtime-locator checks pass for the sanitized artifacts.
No model/prompt/decoding/rubric/retrieval/threshold settings were tuned on outcomes.

Implementation preflights are preserved separately and excluded from all pilot
metrics: `local-sandbox-preflight`, `local-development-first`,
`local-interruption-development`, `local-order-identity-development`,
`local-silence-cache-development` and `captioner-silence-cache-development` under
`output/judges/v1.2/pilot`. Sandbox cache restrictions initially prevented
resampling. Deterministic review corrected exact candidate-ID reversal and silence
cache separation; both planning and analysis now reject duplicate generation keys.
Affected runtime identities were refrozen and full pilots rerun. These changes
correct execution accounting, not quality settings.

### Decision and proposed remediation

The eligible shortlist is empty: **no-go for TASK-021/final inference**. This is
the completed current pilot/selection deliverable, not a claim that hosted
reliability is fully measured or that every candidate was rejected on quality.
Both hosted identities remain pending and have no authorization receipt. Prior
bounded failures and the full paced recovery attempt remain independently visible.

Do not repair responses, tune on these pilot queries, increase exhausted retry
budgets, switch to paid resources or start final inference. Any subsequent
remediation must be separately versioned, developed only on the development split
and followed by a fresh full pilot. Proposed work: investigate local constant-score/
position behavior; improve caption information and text-judge abstention handling;
and resolve exact-model free-resource availability/strict hosted output failures.
None of those proposals is implemented or presumed to succeed here. Optional
Flamingo remains excluded and other pending candidates deferred.

## Interpretation and limits

Zero usable human observations; the excluded first-try session was not read and
no human data collected. No human agreement, independent musical ground truth or
retrieval-quality claim follows from these controls. TASK-021 is outside scope.
Any measured failure requires a separately versioned remediation and fresh pilot;
resource unavailability remains pending.
