# Qwen3-Omni Instruct on the existing judge task

## State

Preparation/development in progress. No measured acceptance or reliability claim.
The separate simpler task starts only after this existing-task test is recorded.

## Updated

2026-11-06.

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

Real native development and eligible full-pilot outcomes: TODO after verified
weights and execution. Preserve every failure and terminal cached presentation.

## Interpretation and limits

This tests the old task with a new pinned model, not a simpler rubric. Successful
formatting cannot establish reliable musical relevance. Future simplification is
separate and cannot reinterpret these scores or change this pilot's thresholds.
No paid calls, final inference, TASK-021, excluded-session access or new human
collection. Zero usable human observations; no agreement claim.
