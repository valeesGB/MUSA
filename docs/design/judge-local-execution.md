# Local direct-audio judge execution

## State

Implemented TASK-019 adapter; bounded development smoke observations are recorded
separately. Successful JSON generation does not validate musical judging quality.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[local survey](../literature/judge-local-models-2026-11-06.md),
[adapter](../../src/musa/judging/local.py),
[smoke command](../../scripts/smoke_local_judge.py),
[development observations](../experiments/2026-11-06-local-judge-smoke.md).

## Behavior

`LocalAudioAdapter.judge(ExecutionInput, RunConfig)` implements only
`local_audio` using `Qwen/Qwen2-Audio-7B-Instruct` revision
`0a095220c30b7b31434169c3086508ef3ea5bf0a`. Other identities fail explicitly.
The shared runtime loads cached model and processor files locally with
`local_files_only=True` and `trust_remote_code=False`, BF16 evaluation and explicit
CUDA device selection. Loading is lazy so contract checks do not import GPU
libraries or load weights.

The adapter revalidates contract models and processed-file hashes before calling
the runtime. Its model text is the exact frozen prompt followed by `INPUT JSON`
and the request returned by the contract allowlist. Runtime file paths, original
source hashes, system memberships, ranks, catalog labels and scores stay outside
the model text. Ordered audio inputs correspond to the opaque candidate order.
The shared runtime attaches opaque audio placeholders and supplies whole verified
mono 16 kHz waveforms; preprocessing and source checks belong to the common runner.

Responses must be a single JSON object valid under the strict judgment schema and
must match request ID, presentation ID, family, mode and candidate order. Numeric
scores are strict integers 1–5. Markdown fences, malformed JSON, duplicate keys,
wrong identities and invalid values fail permanently. No extraction, repair,
clamping or score synthesis is performed; original raw output is retained.

Missing weights/imports and known out-of-memory failures return nonretryable
`resource_unavailable`, which is pending availability rather than a measured
quality failure. Invalid or unavailable processed files return `input_error`
without inference. Other runtime failures remain explicit. A runtime deadline
flag returns retryable `timeout` even if partial output can parse. The common
runner owns bounded retry, cache identity, attempt accounting and persistence.

The smoke script selects the first frozen development query and its first two
eligible opaque candidates in sorted candidate-ID order, then executes one
pointwise and one pairwise request. It uses the frozen prompt and settings
without tuning, writes raw runtime manifests outside Git, and emits a sanitized
receipt with exact configuration, hashes, latency, token counts and peak allocated
VRAM. It never reads pilot or final inputs for judge inference.

## Development format remediation

[Protocol v1.1](../evaluation/judge-protocol-v1.1.md) adds generation-time grammar filtering; scores/evidence/abstentions remain model-selected and raw output still passes strict validation. [Real development checks](../experiments/2026-11-06-structured-judge-smoke.md) now pass for both local families. The v1 failures remain recorded; no reliability or final-study acceptance is implied.
