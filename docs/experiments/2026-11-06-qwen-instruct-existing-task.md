# Qwen3-Omni Instruct on the existing judge task

## State

Recorded native acceptance and completed existing-task pilot: reliability no-go.
The requested simpler-task stage follows this saved outcome.

## Updated

2026-11-07.

## Related records

[TASK-024](../tasks/TASK-024-qwen-simple-judges.md),
[v1.6 profile](../evaluation/judge-protocol-v1.6.md),
[prior MOSS result](2026-11-06-moss-structured-judge.md).

## Question and reproducibility context

The user asks to test Qwen3-Omni Instruct first, then simplify relevance judging.
Implementation frozen at `23dbfe2`, branch `task-024-qwen-simple-judges` based on
unmerged PR #49 (`95fba08`), preserving its #47/#42–#46 prerequisites.

Pinned public model `Qwen/Qwen3-Omni-30B-A3B-Instruct`, revision
`26291f793822fb6be9555850f06dfe95f2d7e695`; 70,523,299,202 weight bytes.
Hugging Face metadata reports ungated, `license: other`,
`license_name: apache-2.0`. No access terms are accepted automatically.

Use `requirements/omni.lock`, Python 3.12.14, Torch 2.6.0, Transformers 5.6.0,
BF16/SDPA on two explicitly balanced RTX A6000 GPUs, 40 GiB/device budgets, no
CPU/disk offload or quantization. Disable native talker after loading; request
text only with non-thinking formatting. Greedy generation, seed 20261106,
768-token budget, 180-second cooperative deadline and existing strict grammar.
Prompt/rubric bytes, retrieval/pool/splits, counts and thresholds remain unchanged.

## Commands

```sh
export UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv
uv run --no-sync python scripts/prepare_open_judge.py --candidate qwen3-omni-instruct --output output/judges/open-audio-candidates/qwen3-omni-instruct/weights-verified.json
uv run --no-sync pytest tests/test_judge_*.py -q
uv run --no-sync python scripts/smoke_open_judge.py --protocol benchmarks/judges/v1.6 --device cuda:0,1 --output output/judges/open-audio-candidates/qwen3-omni-instruct/development-v1
uv run --no-sync python scripts/configure_judge.py --family local_audio --protocol benchmarks/judges/v1.6 --device cuda:0,1 --output output/judges/v1.6/pilot/qwen-instruct/config.json
uv run --no-sync python scripts/prepare_judge_pilot.py --pool-dir output/judges/v1/pools --protocol benchmarks/judges/v1.6 --device cuda:0,1 --config output/judges/v1.6/pilot/qwen-instruct/config.json --output output/judges/v1.6/pilot/qwen-instruct/plan.json
```

The smoke command runs only after all pinned weight hashes verify. Preparing a
pilot plan performs no inference and does not admit a candidate. Only development
acceptance permits its generation requests to run.

## Outputs and observations

Initial unit checks found LMFE's packaged Transformers helper importing a tokenizer
class from a path removed in Transformers 5.6. No inference occurred with that
broken setup. A project bridge now uses LMFE public-core APIs with its contextual
zero-prefix token decoding convention, special-ID snapshot and EOS handling;
no installed package is patched. All 125 focused judging tests pass in the actual
Omni environment, including tokenizer-prefix/EOS tests and strict Instruct channel
binding. Old Thinking behavior and output restrictions remain covered.

Plan `a6dea59cee0b440dc0554f8b7f22246520c657ec5e6d460e83f329efe889251a`
contains 124 items: 42 ordinary, 10 repeat, 20 order-swap, 10 identity, 10 mismatch,
10 silence, two corruption fixtures and twenty leakage checks. There are 102
unique generation requests. All 75 ranked slots and exclusions are retained;
44 ready memberships deduplicate to 42 query/audio units. Existing pool hashes
verify. The plan is prepared; no pilot inference has occurred yet.

All 70,523,299,202 weight bytes verify against pinned LFS hashes; [receipt](artifacts/qwen-instruct/weights-verified.json).
Native CPU preprocessing accepts two separate arrays at 16 kHz with non-thinking
formatting. Native pointwise and pairwise checks both complete in one attempt,
with unchanged terminal resume and independent strict raw parsing.
[Development evidence](artifacts/qwen-instruct/development.json) contains exact
configuration, raw responses, hashes, usage and load maps. Pointwise generation:
16.704234 seconds, 937 input / 139 output tokens; pairwise: 30.691154 seconds,
1055 / 234 tokens. Model load 14.029497 seconds separate. Formatting setup
3.616710 / 4.803866 seconds. Peak allocated bytes reach 35,690,253,824 on GPU 0
and 28,476,949,504 on GPU 1. Native load-map metadata retains entries for the
talker/code2wav modules deleted before generation; this is the original dispatch
map, not a claim that audio output is active. No CPU/disk offload occurs.

Real development is recorded on 2026-11-07, after preparation began 2026-11-06.
Full existing-task pilot is now running. Stop after one completed presentation,
record its file hash, then resume all remaining work. The same frozen source,
configuration and plan remain fixed until completion. Full-pilot result: **no-go**. All 102 generations complete with valid output,
zero terminal errors, zero missing/unavailable work. Coverage 37/42, repeats 8/10,
order consistency 3/10 and real-over-silence 8/10 fail unchanged >=0.9 gates.
Identity 10/10, silence 10/10, corruption 2/2 and leakage 20/20 pass; ordinary
errors 0/42 pass <=0.05. Caption verbosity is inapplicable. The complete
[generated report](artifacts/qwen-instruct/summary.md) gives every exact numerator,
denominator, threshold and result. [Sanitized pilot evidence](artifacts/qwen-instruct/pilot.json)
contains all unmodified raw outputs and original file/configuration hashes.

Independent original/artifact analysis parses 102 raw responses and reproduces all
nine applicable gates. Full terminal resume changes none of the 102 manifests;
the first pre-restart result is unchanged, summary recomputation is identical and
the exact failed receipt rejects final inference. [Verification](artifacts/qwen-instruct/verification.json).
No simpler-task implementation starts before this Qwen test is recorded.

## Interpretation and limits

This tests the old task with a new pinned model, not a simpler rubric. Successful
formatting cannot establish reliable musical relevance. Future simplification is
separate and cannot reinterpret these scores or change this pilot's thresholds.
No paid calls, final inference, TASK-021, excluded-session access or new human
collection. Zero usable human observations; no agreement claim.

## Completed-pilot resources

102 known generation attempts; 16 overall abstentions and 196 unsupported candidate/dimension ratings. Observed input/output tokens: 113210 / 20844. Adapter latency excluding loading: 2902.037165 seconds; model loading: 27.974343 seconds. API charge zero; hardware/electricity/total monetary cost unknown. Zero human observations; agreement null.

Exact configuration `39b085671499cd24caa6a05f8dd1a528679c3c3ec788f00530d8508f3364f650`; protocol `c1a49f110af0d99f84eb289d697da6e7b823a23cae86287c15f5f4b5b174e20a`. Native source remains frozen at `23dbfe2`; later simpler-task source changes require that checkout for existing-task runtime/configuration validation. Old artifacts remain independently analyzable without native inference.

Post-run commands use the same existing scripts as the earlier MOSS experiment:

```sh
uv run --no-sync python scripts/summarize_judge_pilot.py --plan output/judges/v1.6/pilot/qwen-instruct/plan.json --config output/judges/v1.6/pilot/qwen-instruct/config.json --output-dir output/judges/v1.6/pilot/qwen-instruct/runs --summary output/judges/v1.6/pilot/qwen-instruct/summary.json --receipt output/judges/v1.6/pilot/qwen-instruct/receipt.json
uv run --no-sync python scripts/verify_judge_pilot.py output/judges/v1.6/pilot/qwen-instruct
uv run --no-sync python scripts/export_judge_pilot.py output/judges/v1.6/pilot/qwen-instruct --output docs/experiments/artifacts/qwen-instruct/pilot.json
uv run --no-sync python scripts/verify_judge_pilot.py docs/experiments/artifacts/qwen-instruct/pilot.json --artifact
uv run --no-sync python scripts/report_judge_pilot.py docs/experiments/artifacts/qwen-instruct/pilot.json --output docs/experiments/artifacts/qwen-instruct/summary.md
```

Re-run the same native execution command after completion and compare SHA-256
maps of all manifests; the verification artifact records them. All tests and
recounts precede simpler-task implementation. No existing-task tuning on outcomes.
