# Local caption generation and text judging

## State

Implemented for TASK-019, with development-only smoke observations on 2026-11-06.
No pilot gate passed and no final relevance study is authorized by these results.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[contracts](judge-contracts-v1.md),
[survey](../literature/judge-caption-models-2026-11-06.md),
[runtime](../../src/musa/judging/qwen_runtime.py),
[caption adapters](../../src/musa/judging/caption.py),
[caption CLI](../../scripts/generate_judge_captions.py),
[environment lock](../../requirements/judges.lock).

## Runtime and provenance

`QwenRuntime(model_id, revision, device)` admits only the pinned Qwen2-Audio and
Qwen2.5-7B-Instruct checkpoints in the survey. It lazily loads cached public weights,
processor/tokenizer with `local_files_only=True` and `trust_remote_code=False`,
uses the explicit CUDA device, bfloat16 evaluation, inference mode, greedy decoding,
frozen generation token limit and seed. Audio arrays enter AutoProcessor in supplied
candidate order with opaque numbered references; source paths never enter model
text. Preprocessing rejects anything other than finite mono 16 kHz audio of at
most 30 seconds. Shared runner preprocessing owns waveform conversion/hash checks.

Runtime returns raw text plus actual input/output token counts, generation elapsed
seconds, load seconds and peak allocated CUDA memory. Load seconds are reported
once per runtime instance (initial smoke predates this accounting change and repeats
the same initial load field for its second caption; count that load once). Memory
is peak allocated bytes, not reserved memory or an isolated benchmark. Transformers
`max_time` is a cooperative generation stopping limit, allowing a final decoding
step to finish. `timeout_exceeded` makes the adapter return an explicit retryable
error with no numeric judgment. Initialization time is recorded separately.

`CaptionCache.generate` sees only an audio asset and frozen independent caption
configuration; it never receives the retrieval query, catalog tags, system or rank.
Its SHA-256 identity includes source/processed audio hashes and complete captioner
configuration, preprocessing, decoding, implementation and environment identity.
Caption provenance stores the exact model/revision/prompt and content digests.
One generated caption can be rebound to another presentation's opaque ID without
another model call. Text judges see only an allowlisted request, with captions and
query/constraints. All three dimensions remain present in JSON; caption musical_fit
and production_usability must be unsupported/null. Parsing is strict; no fence
stripping, type coercion, repair or malformed-response retry is performed.

Cache envelopes bind serialized record digests. Atomic file replacement and a
nonblocking process writer lock prevent partial writes/concurrent generation.
An interrupted reservation is durable before model invocation; explicit retry
preserves attempts and is capped by max_attempts. Failed/empty/timed-out generations
preserve raw response/usage and are never cached as successful captions. A corrupt
cache fails closed rather than regenerating silently. File-path changes alone do
not invalidate the caption identity; changed processed bytes do.

## Commands and smoke limits

Use the isolated judge environment, installed with uv from the pinned lock. Public
weight downloads are separate and their immutable model revisions must already
exist in the persistent Hugging Face cache. The CLI accepts an explicit split,
deduplicates original audio hashes, generates a fixed two-second silence control,
and writes `captions.json` keyed by source hash with caption/provenance/usage.
An optional limit bounds development smoke work; it does not define pilot sampling.

```sh
PYTHONPATH=src uv run --no-project /home/giacolees/.cache/musa-judge-venv/bin/python \
  scripts/generate_judge_captions.py \
  --pool output/judges/v1/pools/pool.json \
  --audio-root output/judges/v1/pools \
  --output output/judges/v1/smoke-caption \
  --protocol benchmarks/judges/v1 --split development --limit 1 --device cuda:0
```

The development smoke generated one real loop caption and the fixed silence
caption. Generation times were 3.12 and 2.42 seconds, with a 4.27-second initial
load and peak allocated memory 17.24/16.97 GB decimal. The model hallucinated an
instrumental arrangement on silence and guessed exact key/tempo despite the fixed
prompt. This is a recorded model failure, not a validated silence description.
The real caption likewise guessed exact key/tempo. No prompt was changed in
response. Caption text judging then ran once on the same real development input:
2.93-second load, 6.10-second generation, 983 input/211 output tokens, peak 15.48 GB.
It returned empty evidence and unsupported caption dimensions marked abstain;
strict validation produced permanent malformed_response with all scores null.
Raw text and no-score failure manifest are retained under
`output/judges/v1/smoke-caption/text-judge/` (generated output, not committed).
These observations establish local execution and failure accounting, not useful
judgments or pilot acceptance. The protocol's pilot controls remain mandatory.

An initial smoke import required pandas through shared retrieval-contract imports;
the environment was completed and subsequently pinned to pandas 2.2.3, pyarrow
19.0.1 and tqdm 4.67.1. The first captions precede that pin update and retain their
original lock digest. A subsequent exact source/processed binding check exposed
libsndfile FLOAT WAV PEAK timestamps: identical samples serialized at different
times had different hashes. The shared runner owns the deterministic serialization
fix. The text follow-up used the original verified processed-byte snapshot, avoiding
any claim that regenerated bytes matched. Initial observations must not be reused
as final-configuration evidence. Model snapshot file inventory/hashes are stored
in `output/judges/v1/smoke-caption/model-inventory.json`; no weights enter Git.

## Verification

`uv run --no-project /home/giacolees/Projects/musa/.venv/bin/python -m pytest
 tests/test_judge_caption.py -q` passes ten focused tests. Tests cover independent
caption inputs, cache reuse across opaque IDs, digest tampering, interruption and
bounded retry, concurrent writers, strict valid/malformed/wrong-item text responses,
explicit timeout errors, raw-response retention and frozen runtime identities.
No paid API or hosted endpoint was invoked. Final generation requires a saved go
receipt for the exact text judge and captioner settings; absence of a receipt leaves
final execution blocked.

## Development format remediation

[Protocol v1.1](../evaluation/judge-protocol-v1.1.md) adds generation-time grammar filtering; scores/evidence/abstentions remain model-selected and raw output still passes strict validation. [Real development checks](../experiments/2026-11-06-structured-judge-smoke.md) now pass for both local families. The v1 failures remain recorded; no reliability or final-study acceptance is implied.
