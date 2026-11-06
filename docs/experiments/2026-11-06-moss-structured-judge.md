# MOSS-Music constrained generation and fresh reliability pilot

## State

Recorded development acceptance; frozen pilot running. No reliability conclusion
or final-inference authorization until the complete saved evidence is analyzed.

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
post-run comparison. No final queries or excluded human records are read.

Pilot result: TODO after complete execution and independent recount. No pilot
outcome changes the model, prompt, grammar or thresholds.

## Interpretation and limits

This remedies schema compliance, not musical reliability. Pairwise development
still marks some audible dimensions unsupported, and the pilot must measure
coverage, stability, order/identity, mismatch and silence without tuning. Local
resource failures remain pending, rather than musical-reliability no-go.
Zero usable human observations; agreement is null. No paid calls, retrieval or
split changes, TASK-021, final inference or human collection.
