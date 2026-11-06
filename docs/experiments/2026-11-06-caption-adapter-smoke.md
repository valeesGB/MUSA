# Caption adapter development smoke

## State

Recorded observations on development audio and synthetic silence only. No paid
calls, pilot acceptance or final-study evidence. Frozen prompt unchanged.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[execution details and commands](../design/judge-caption-execution.md),
[implementation](../../src/musa/judging/caption.py).

## Inputs and commands

Pinned Qwen2-Audio revision `0a095220c30b7b31434169c3086508ef3ea5bf0a` and Qwen2.5
revision `a09a35458c702b33eeacc393d103063234e8bc28`, CUDA0 RTX A6000, bfloat16,
greedy generation max768 tokens, seed20261106, frozen caption/judge prompts.
Caption generation CLI command is recorded in the linked execution document.
The text followup constructed one strict ExecutionInput from the saved caption
provenance and original processed waveform snapshot, then invoked
`Runner(...).run(execution, config, TextCaptionAdapter(QwenRuntime(...)))` through
`uv run --no-project /home/giacolees/.cache/musa-judge-venv/bin/python`.
Generated artifacts are under `output/judges/v1/smoke-caption/`: caption-cache
integrity envelopes, captions.json, text-judge attempt manifest/raw response and
model-inventory.json with snapshot file byte sizes/SHA-256. No weights committed.

The initial code snapshot used the inline caption_config implementation before
root authoritative configuration integration; exact prompt/lock/source digest is
retained in caption provenance. Initial caption lock SHA-256 is
`22bc6b890dfccc7a59863a8464c22683e40bbb92d3d724e5c8288bbc83970274`.
Followup text config and exact digests are in its attempt manifest. These were
bounded development observations, not final-configuration acceptance receipts.

## Observations

One actual development audio hash
`088067c65ede9ff3ce5c4829334105cd60f99b2d431f820c8ba0ddb0c09aaac6` and the canonical
2-second 16kHz PCM16 zero waveform hash
`20eaebffe1816e0ffa6f7f854f5ef4ea80d5349faaf0ce1fec1b713e7fde58fa`
were captioned. Real/silence generation took 3.1211/2.4226 seconds, 85/90 output
tokens, peak allocated VRAM 17,243,607,040/16,967,349,248 bytes. Initial audio-model
load was 4.2668 seconds; count once, despite initial runtime repeating that field.

Silence received a hallucinated synth/bass/drums arrangement with key/tempo/time
signature; the real caption also asserted exact key/tempo against instructions.
No correctness is inferred for either caption. The text judge followup used
983 input/211 output tokens, generation6.1033 seconds, load2.9307 seconds and
15,484,364,288 peak allocated bytes. It returned empty evidence and caption-only
unsupported dimensions as abstain. Strict validation records permanent
malformed_response, one attempt, no ratings, raw text retained. No repair or
prompt adjustment was made. Useful real schema-valid caption judgments remain
pending; the pilot may legitimately fail.

## Implementation verification and limitations

Ten caption-focused tests cover query independence, caching/provenance, tamper,
interruption, bounded retries, writer locks, strict parsing including duplicate
JSON keys, timeout no-score errors and raw retention. Combined with 28 contracts
tests, 38 tests pass using the existing project environment through uv.
`git diff --check` passes. No LaTeX changed.

Dependency imports initially required pandas; the tested lock was subsequently
completed with pandas2.2.3, pyarrow19.0.1 and tqdm4.67.1. Repreparing identical audio
exposed a FLOAT WAV PEAK timestamp changing processed hashes; root runner owns
that deterministic serialization fix. The text followup retained the exact original
verified processed bytes. Root's authoritative configuration/runner, corrected
waveform serialization and stabilized source hashes must freeze before pilot.
