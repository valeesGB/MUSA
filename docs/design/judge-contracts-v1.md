# Judge contracts v1

## State

Implemented contract specification, 2026-11-06. Synthetic validation supplies no
music-quality evidence. Adapter/runner execution remains TASK-019.

## Updated

2026-11-06.

## Related records

[TASK-018](../tasks/TASK-018-judge-contracts.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[implementation](../../src/musa/judging/contracts.py),
[JSON schemas](../../schemas/judges/v1/JudgeManifest.schema.json),
[verification](../experiments/2026-11-06-judge-contracts.md).

## Boundaries and capabilities

`JudgeRequest` accepts English query text and explicit musical constraints only,
with one pointwise or two pairwise opaque candidates. Extra fields are forbidden
at every typed boundary. Canonical sample IDs, filenames, catalog labels/tags,
system, rank and retrieval scores have no public fields. The typed query excludes
retrieval top_k. `ExecutionInput` privately binds ordered candidates to audio
locators and source/processed SHA-256 hashes; unavailable audio has an explicit
missing/error state and reason, permitting preflight failure without inventing a
hash. `to_payload(execution, config)` serializes only the typed request, prompt and
protocol/rubric/prompt hashes. Adapters attach verified waveform bytes by candidate
order; they must never pass runtime paths to providers or dump the whole manifest.
Private system memberships belong in a separate unblinding map, never these models.

| Family | Public evidence | Supported dimensions |
| --- | --- | --- |
| local_audio | Opaque candidate reference plus separately attached verified audio | semantic_match, musical_fit, production_usability subject to rubric availability |
| hosted_audio | Same public audio boundary; adapter must additionally enforce provider access and no-charge policy | Same perceptual limits as local audio |
| caption_text | Independently generated caption text | semantic_match; other two dimensions must be unsupported/null |

`CaptionProvenance` separately records caption text hash, source/processed audio
hashes, captioner identity/revision, generation prompt/hash, preprocessing, decoding,
environment implementation/package-lock hashes and optional seed. Verbosity controls use transformation `repeat_twice`, preserve
source caption/text hash, and require exact `source + '\\n' + source` bytes;
identity captions cannot claim a derived source. Caption text
and provenance/source hashes must agree; neither is supplied to the captioner from
the query. The text judge never receives catalog evidence.

## Output validation

`JudgeJudgment` contains copied request/presentation/family/mode identities,
ordered `CandidateRating` entries, overall status, semantic preference and explicit
error details. `validate_for(request)` rejects foreign IDs, swapped order or
mismatched request metadata. Both pairwise candidates contain all three dimensions.
`DimensionRating` requires strict integer 1–5 only for rated dimensions; bool,
float, numeric strings, out-of-range values and unsupported numeric scores fail.
Evidence contains 1–20 whitespace-separated words. Overall ok requires semantic
ratings for every candidate; abstain/error forbid every numeric rating. Pointwise
preference is not_applicable; successful pairwise preference is first/second/tie,
while abstained/error pairwise output uses abstain. Exact BPM/key are not perceptual
measurements and remain separate deterministic checks. `error_judgment` constructs
compliant no-score errors for malformed provider output or preflight failures.

## Configuration, attempts and resumability

`RunConfig` records immutable model/provider revision, protocol/rubric/prompt
hashes, preprocessing/decoding, optional seed and environment identities including
adapter implementation and package lock SHA-256. Prompt bytes are hash-checked.
Timeout defaults to 120 seconds, at most three attempts, backoff defaults to one
then two seconds. These settings enter the behavior hash. Actual timeout/backoff,
retryable-error classification and atomic persistence are runner responsibilities.

`cache_key(execution, config)` canonicalizes finite JSON and hashes all request,
presentation, config, audio hashes/status and caption provenance fields. Runtime
paths and human-readable asset error messages are excluded. Repeated presentation
IDs intentionally change the key; moved files and changed private membership maps
do not. Query/caption/model/prompt/protocol/decoding/preprocessing/environment/
runner-setting changes invalidate the key. This contract verifies recorded digest
consistency; TASK-019 must verify file bytes before inference and persistence.

`AdapterResult` carries a validated judgment, raw response or reference and usage.
`AttemptRecord` preserves contiguous attempt number, status, latency, usage, raw
response/ref and judgment/error. Pending/running/complete/failed `JudgeManifest`
binds configuration, execution, cache identity and attempts. Completion needs a
successful final attempt; failed attempts cannot contain fabricated scores. A
runner can persist an interrupted placeholder before calling a provider and replace
that attempt on completion; crash recovery retains the interrupted record. Preflight
failure has usage `provider_attempted:false`; provider-attempt counts must use that
flag, not the number of records. No error is a valid rating. Preserve failed attempts
when retrying; enforce the configured attempt budget. Raw provider responses remain
local artifacts; credentials never belong in config, usage or errors.

JSON Schema expresses structural constraints; cross-field/hash/order/capability
invariants require Pydantic validation too. The runner must envelope persisted bytes
with an integrity digest, atomically replace state, reject stale/tampered state,
and validate a cached result against the exact request before reuse. Those behavior
checks are required in TASK-019 and are not implied by schema validation.
