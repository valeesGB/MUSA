# Judge protocol v1.3: native Qwen3-Omni development candidate

## State

Frozen candidate amendment for TASK-023 development; no model adoption or final
inference authorization. Parent [v1.2](judge-protocol-v1.2.md) remains unchanged.

## Updated

2026-11-06.

## Related records

[TASK-023](../tasks/TASK-023-open-audio-judges.md),
[candidate/source audit](judge-open-candidates-v2.md),
[frozen bundle](../../benchmarks/judges/v1.3/protocol.json).

## Exact scope

Select pinned Qwen3-Omni Thinking, BF16/SDPA explicitly sharded across GPU 0/1,
40 GiB memory-map budgets per device, no CPU/disk offload or quantization, isolated
`requirements/omni.lock`. Native whole waveforms remain verified mono 16 kHz and
<=30 seconds. Single/pairwise arrays remain distinct, never concatenated.

The local native profile uses greedy 4,096-token generation, seed 20261106 and a
180-second cooperative generation deadline. This budget includes native reasoning
and final JSON. Accept a strict final JSON object directly or after one complete
leading native reasoning block. Retain full raw output; no fences/substrings/field
repair. No generation-time JSON grammar constrains the native reasoning channel.

All original prompt/rubric bytes, query/audio ownership, retrieval configuration,
pilot counts, deterministic selection and thresholds remain identical to v1.2.
The protocol/model/source/lock/configuration changes invalidate old caches and
require a fresh full pilot after development acceptance. Other judge families are
not reselected by this local override. No TASK-021 or human data collection.
