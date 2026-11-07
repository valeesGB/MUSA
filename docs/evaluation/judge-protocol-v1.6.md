# Judge protocol v1.6: Qwen3-Omni Instruct on the existing task

## State

Frozen local candidate profile. Native development passes; the complete pilot is
reliability no-go. [Evidence](../experiments/2026-11-06-qwen-instruct-existing-task.md).
Existing rubric, controls and gates remain unchanged. No final authorization.

## Updated

2026-11-07.

## Related records

[TASK-024](../tasks/TASK-024-qwen-simple-judges.md),
[parent v1.5](judge-protocol-v1.5.md),
[bundle](../../benchmarks/judges/v1.6/protocol.json).

## Exact scope

Pinned `Qwen/Qwen3-Omni-30B-A3B-Instruct` revision
`26291f793822fb6be9555850f06dfe95f2d7e695`, ungated, 70,523,299,202 weight bytes.
Card metadata declares `license: other`, `license_name: apache-2.0`; retain both.
Native Transformers 5.6.0 / Torch 2.6.0 in unchanged `requirements/omni.lock`.
Load BF16/SDPA with explicit balanced two-GPU sharding and 40 GiB/device budgets;
no quantization or CPU/disk offload. Disable the native talker after loading and
request text output only, with non-thinking chat formatting.

Native one/two complete 16 kHz arrays remain distinct. Greedy 768-token generation,
seed 20261106, 180-second cooperative deadline. Use the existing strict generation
regex, preserving model choice of score/evidence/abstention/preference. Copy-bound
metadata and schema remain strictly checked; no output or reasoning-channel repair.
A project bridge uses LMFE public core APIs because its packaged Transformers
helper imports a tokenizer class from a location removed in Transformers 5.6.
No installed package is patched; token normalization and EOS behavior are tested.

Prompt/rubric bytes, query/corpus splits, retrieval, all controls and thresholds
are identical to v1.5. A fresh full existing-task pilot is required after development
acceptance. The user requires recording this test before implementing the separate
simpler task. Neither task authorizes final inference or new human collection.
