# Hosted judge execution

## State

Implemented adapter with real hosted development acceptance under
[v1.2](../evaluation/judge-protocol-v1.2.md). [Evidence](../experiments/2026-11-06-hosted-judge-v1.2.md)
records strict pointwise/pairwise output and resume. Earlier 3.8 failures and offline
fixtures remain historical; no musical reliability or automated billing audit.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[protocol](../evaluation/judge-protocol-v1.md),
[hosted source survey](../literature/judge-hosted-models-2026-11-06.md).

## Interface and gate

`musa.judging.hosted.GeminiAdapter.judge(execution, config)` returns the shared
`AdapterResult`, including explicit error judgments. The runner owns preprocessing,
retries and persistence; the adapter makes at most one HTTP request per invocation.
Use family `hosted_audio`, provider `google`, explicit v1.2 model
`gemini-3.5-flash-lite` and `thinking_level=minimal`, decoding
`do_sample=false,max_new_tokens=768`, and the frozen prompt. The provider-side
revision is mutable and is recorded from `modelVersion`; requested revision remains
in the run configuration and must not be represented as immutable weights.
Historical v1/v1.1 retain 3.8/low; the adapter supports only those two exact
model/thinking combinations, rejects revision mismatch and never falls back.

`GEMINI_API_KEY` is read at execution time, never logged. Absent credentials produce
`unavailable_credentials` with `usage.provider_attempted=false`. A key never proves
entitlement. Required configuration environment fields:

- `provider_project_id`: project reference matching independently reviewed evidence.
- `zero_charge_evidence_path`: local JSON evidence file, outside committed secrets.
- `zero_charge_evidence_sha256`: exact evidence bytes hash, binding access review to
  configuration/cache identity. Changed evidence fails closed.

Evidence requires exact `provider=google`, model ID, model revision and project ID
matches, `verified=true`, nonempty `verified_at` and `verification_reference`, plus
`billing_disabled=true` or `enforceable_zero_charge_quota=true`. These fields are
review attestations, not an automatic provider-account audit. Supply them only
after independently confirming access and enforceable zero billing. No credentials
or private account data belong in evidence committed to Git. Missing/mismatched
proof returns `zero_charge_unverified` before any HTTP request. No paid fallback,
billing activation, credits or model substitution exists.

Only sanitized evidence hash, provider/model and enforcement booleans enter usage;
paths, project identifiers and arbitrary evidence fields are omitted. Do not add
secrets to the configuration: run manifests persist configuration for reproduction.

## Request, response and failure behavior

[Official REST generateContent reference](https://ai.google.dev/api/generate-content)
was retrieved read-only on 2026-11-06 (web Markdown content-type failure; successful
`curl -sSL --fail --max-time 30` fallback). The adapter posts to the fixed Google
`v1beta/models/gemini-3.8-flash:generateContent` endpoint using `x-goog-api-key`.
Only allowlisted query/opaque-candidate request fields and frozen prompt reach the
provider. Verified processed WAV bytes use inline base64 `audio/wav`; source paths,
filenames and private membership metadata are never included. The runner must
supply verified full-length mono 16 kHz WAV assets no longer than 30 seconds.
Adapter rechecks processed byte hashes before sending. No uploads occur in tests.

Generation uses temperature zero, a 768-token output cap, JSON MIME response and
low thinking. Local `do_sample=false` maps to temperature zero, not a claim of
hosted bitwise determinism; there is no unsupported seed field sent to Gemini.
Structured JSON is parsed strictly and bound to exact request/candidate identity.
Truncated/blocked/non-STOP or malformed responses are terminal explicit errors;
provider text is never repaired into scores. Usage metadata and returned model
version are retained. HTTP error bodies and exception messages are omitted to
avoid inadvertently persisting credentials. Only timeout, connection errors,
429 and HTTP 5xx receive retryable flags; the runner controls bounded retries.

## Verification

`UV_PROJECT_ENVIRONMENT=/home/giacolees/Projects/musa/.venv uv run --no-sync pytest tests/test_judge_hosted.py -q`
passes 15 tests covering no-call credential/charge gates, evidence hash binding,
blinded payload, model-version provenance, sanitized failures and retry classes.
These tests use injected fake transport exclusively; real account entitlement,
regional use conditions, API compatibility and audio scoring remain unverified.

## Real smoke follow-up — 2026-11-06

The [bounded smoke command](../experiments/2026-11-06-hosted-judge-smoke.md)
loads ignored `.env` explicitly with `uv run --env-file .env`. It reads
`MUSA_ZERO_CHARGE_EVIDENCE_PATH` and `GOOGLE_CLOUD_PROJECT`, binds the evidence
hash into configuration, and uses only `GEMINI_API_KEY` for authentication.
The user confirmed disabled billing; the evidence gate passed. Real requests
failed with HTTP 503 twice and a timeout; model/schema acceptance is unverified.
The initial offline-only state above is historical.
