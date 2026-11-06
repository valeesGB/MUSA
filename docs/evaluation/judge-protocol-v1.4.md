# Judge protocol v1.4: native MOSS-Music development candidate

## State

Frozen development amendment; format acceptance failed. No pilot admission or
final inference authorization. [V1.2](judge-protocol-v1.2.md) is preserved.

## Updated

2026-11-06.

## Related records

[TASK-023](../tasks/TASK-023-open-audio-judges.md),
[candidate audit](judge-open-candidates-v2.md),
[observations](../experiments/2026-11-06-open-audio-judges.md),
[bundle](../../benchmarks/judges/v1.4/protocol.json).

## Exact scope

Pinned MOSS-Music-8B-Instruct weights, BF16/SDPA on GPU 0, no quantization or
CPU/disk offload, isolated `requirements/moss.lock` using the official recommended
Transformers 4.57.1 / Torch 2.9.1. The four upstream native inference source files
are pinned and checked against configuration-bound SHA-256 hashes before import.
Use the official GitHub `src` inference classes: the Hugging Face minimal config
shim does not perform the same audio-config conversion. No upstream code is
patched, and automatic remote code loading is disabled.

Use distinct whole mono 16 kHz waveforms <=30 seconds, with one explicit native
audio span per candidate, preserving candidate order. Greedy 768-token generation,
seed 20261106, native thinking disabled, 120-second cooperative deadline; require
strict JSON directly, without grammar constraints, channel extraction or repair.
The prompt/rubric, pool, splits, retrieval settings, control counts and thresholds
are unchanged from v1.2. Only the explicit local model/runtime override changes.

Both development responses failed schema validation. A proposed format remedy
must be separately versioned and pass fresh development checks before a full
unchanged-threshold pilot; this profile supplies no reliability measurement.
