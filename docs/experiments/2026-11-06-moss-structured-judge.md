# MOSS-Music constrained generation and fresh reliability pilot

## State

Recorded development acceptance and completed frozen pilot. Format remediation
succeeds; exact v1.5 reliability decision is no-go. No final-inference authorization.

## Updated

2026-11-06.

## Related records

[TASK-023](../tasks/TASK-023-open-audio-judges.md),
[protocol v1.5](../evaluation/judge-protocol-v1.5.md),
[previous failures](2026-11-06-open-audio-judges.md),
[PR #49](https://github.com/valeesGB/MUSA/pull/49).

## Question and reproducibility context

The user requested making MOSS work after its unconstrained responses failed
schema validation. Can generation-time constraints supply valid native judgments,
and does the exact resulting configuration pass the unchanged reliability pilot?

Implementation frozen at `bc57bbf` on `task-023-open-audio-judges`. Pinned weights,
four reviewed upstream native source hashes and separate-audio processor are
unchanged from v1.4. Preserve all prior failures and locks. New
`requirements/moss-structured.lock` constrains all existing MOSS packages to the
old lock and adds LMFE 0.11.3 / interegular 0.3.3. Torch 2.9.1 / Transformers
4.57.1, Python 3.12.14, RTX A6000 GPU 0, BF16/SDPA, no quantization/offload.
Generation remains greedy, seed 20261106, 768 tokens and 120 seconds; native
thinking remains disabled. The grammar constrains generation, without repairing
finished responses or choosing semantic scores/preferences.

## Commands

Run from repository root, sequential GPU processes:

```sh
uv pip compile requirements/moss-structured.in --constraint requirements/moss.lock -o requirements/moss-structured.lock
uv pip sync --python /home/giacolees/.cache/musa-moss-venv/bin/python requirements/moss-structured.lock
export UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv
uv run --no-sync pytest tests/test_judge_*.py -q
uv run --no-sync python scripts/smoke_open_judge.py --protocol benchmarks/judges/v1.5 --device cuda:0 --output output/judges/open-audio-candidates/MOSS-Music-8B-Instruct/development-v1.5-final
uv run --no-sync python scripts/export_open_judge_development.py output/judges/open-audio-candidates/MOSS-Music-8B-Instruct/development-v1.5-final --output docs/experiments/artifacts/open-audio-judges/moss-structured-development.json
uv run --no-sync python scripts/configure_judge.py --family local_audio --protocol benchmarks/judges/v1.5 --device cuda:0 --output output/judges/v1.5/pilot/moss/config.json
uv run --no-sync python scripts/prepare_judge_pilot.py --pool-dir output/judges/v1/pools --protocol benchmarks/judges/v1.5 --device cuda:0 --config output/judges/v1.5/pilot/moss/config.json --output output/judges/v1.5/pilot/moss/plan.json
uv run --no-sync python scripts/run_judges.py --protocol benchmarks/judges/v1.5 --device cuda:0 --plan output/judges/v1.5/pilot/moss/plan.json --config output/judges/v1.5/pilot/moss/config.json --output-dir output/judges/v1.5/pilot/moss/runs --max-new 1
uv run --no-sync python scripts/run_judges.py --protocol benchmarks/judges/v1.5 --device cuda:0 --plan output/judges/v1.5/pilot/moss/plan.json --config output/judges/v1.5/pilot/moss/config.json --output-dir output/judges/v1.5/pilot/moss/runs
```

## Outputs and observations

121 focused judging tests pass in the isolated MOSS environment. The final
[development artifact](artifacts/open-audio-judges/moss-structured-development.json)
contains both raw responses, exact identical development/pilot configuration,
manifest/receipt hashes, token counts and independent strict parsing checks.
Pointwise completes in 20.738859 generation seconds, 949 input / 175 output tokens;
pairwise in 39.625677 seconds, 1067 / 292 tokens. Model load 4.614922 seconds
separate; format setup 8.435978 / 4.809233 seconds. Exact values remain in JSON.
Both complete in one attempt and terminal resume is unchanged. Peak allocated
VRAM 18,620,152,320 bytes. API charge zero; hardware/electricity/total cost unknown.

An earlier development-only check is retained under `development-v1.5`, with its
precanonical protocol snapshot; both outputs also pass. The final check above
uses the committed canonical bundle and implementation, never overwritten caches.

Pilot planning verifies the existing pool hashes. All 75 ranked slots and
exclusions remain in coverage; 44 ready memberships deduplicate to 42 query/audio
units. Plan `3e5c1f427acdfc9f9084a3f4d0eab533e2d769dfbe47e458c529026e637a2a84`
contains 124 items: ordinary 42, repeat 10, order-swap 20, identity 10, mismatch 10,
silence 10, corruption 2 and leakage 20. There are 102 distinct generation cache
keys; repeat first presentations reuse ordinary ratings, second presentations
invoke independent generation. Corruption/leakage are pre-provider controls.
Identity IDs differ but bytes match; reverse presentations preserve audio IDs.

The execution stops after one completed presentation, then resumes using its
unchanged manifest. `resume-before.json` records its original file digest for
post-run comparison. No final query is submitted for judgment, and no excluded human record is read.

Pilot completed: 102/102 valid responses in 102 attempts, zero terminal errors,
zero missing/unavailable work. Twenty overall abstentions and 176 unsupported
candidate/dimension ratings are retained. All nine applicable gates are
independently recounted from unmodified raw responses, both in the original
private bundle and the sanitized export. No pilot outcome changes implementation,
prompt, grammar or thresholds.

| Gate | Numerator / denominator | Frozen threshold | Result |
| --- | --- | --- | --- |
| Semantic coverage | 31/42 | >=0.9 | fail |
| Ordinary terminal errors | 0/42 | <=0.05 | pass |
| Repeat score difference <=1 | 8/10 | >=0.9 | fail |
| Order consistency | 8/10 | >=0.9 | fail |
| Identical-input ties | 9/10 | >=0.9 | pass |
| Real audio over silence | 2/10 | >=0.9 | fail |
| Silence detection / low rating | 10/10 | >=0.9 | pass |
| Corruption rejection | 2/2 | 1.0 | pass |
| Leakage checks | 20/20 | 1.0 | pass |

Caption verbosity is inapplicable to this direct-audio family. Comparisons use
exact fractions; no rounded gate decisions. All 75 ranked slots, exclusions and
42 eligible units remain accounted for in the [generated report](artifacts/open-audio-judges/moss-structured-summary.md).

Pilot adapter latency is 3052.521950 seconds excluding model load; generation
2730.536455 seconds and format setup 312.765432 seconds are recorded separately.
Model loading totals 10.316109 seconds across the first stopped process and the
resumed process. Peak allocated VRAM is 18,861,289,472 bytes. Observed usage:
114,716 input and 25,280 output tokens. API charge zero; total monetary cost
unknown because hardware/electricity are unmeasured. Exact per-attempt values
are in the [sanitized pilot evidence](artifacts/open-audio-judges/moss-structured-pilot.json).

The complete terminal CLI resume changes none of the 102 manifest hashes, and
the first pre-restart manifest is unchanged. Summary recomputation is identical.
The exact failed receipt rejects final inference, and runtime/configuration
identity validation still passes after execution. [Verification record](artifacts/open-audio-judges/moss-structured-verification.json)
retains all manifest hashes and assertions. No new provider calls occur on resume.

Post-run commands (same environment):

```sh
uv run --no-sync python scripts/summarize_judge_pilot.py --plan output/judges/v1.5/pilot/moss/plan.json --config output/judges/v1.5/pilot/moss/config.json --output-dir output/judges/v1.5/pilot/moss/runs --summary output/judges/v1.5/pilot/moss/summary.json --receipt output/judges/v1.5/pilot/moss/receipt.json
uv run --no-sync python scripts/verify_judge_pilot.py output/judges/v1.5/pilot/moss
uv run --no-sync python scripts/export_judge_pilot.py output/judges/v1.5/pilot/moss --output docs/experiments/artifacts/open-audio-judges/moss-structured-pilot.json
uv run --no-sync python scripts/verify_judge_pilot.py docs/experiments/artifacts/open-audio-judges/moss-structured-pilot.json --artifact
uv run --no-sync python scripts/report_judge_pilot.py docs/experiments/artifacts/open-audio-judges/moss-structured-pilot.json --output docs/experiments/artifacts/open-audio-judges/moss-structured-summary.md
```

Re-run the last execution command from the earlier block after completion to
verify terminal resume. SHA-256 each manifest before/after and compare maps;
load `resume-before.json` to compare the first presentation's original digest.
`validate_go_receipt` with this receipt/config/public pool raises
`ValueError('missing, failed or stale exact-configuration pilot go')`.

Exact configuration: `61def957b4d726c02d00593701a04a3f3a1bd36a498b12f607b98af0f26dde12`.
Protocol: `1777052a6b98494adf721e6af3ef0ad57ec79972e1aa3e286f383878b44307db`.
All implementation remains at `bc57bbf`; later commits contain documentation and
sanitized observations only.

## Interpretation and limits

This remedies schema compliance but does not produce an adopted reliable judge.
The completed pilot fails coverage, repeat stability, order consistency and
real-over-silence preference. Silence/identity controls pass at their unchanged
thresholds. These conclusions apply to this exact configuration on this small
pilot, not all possible MOSS uses or human relevance agreement. Local resource
failures would remain pending; none occurred in this pilot.

Proposed remediation is future work: version any development-only changes to
prompt modality handling or judge architecture, preserving all negative evidence;
require fresh development acceptance and a complete fresh pilot. Do not tune the
current profile on these pilot outcomes or relax thresholds.
Zero usable human observations; agreement is null. No paid calls, retrieval or
split changes, TASK-021, final inference or human collection.
