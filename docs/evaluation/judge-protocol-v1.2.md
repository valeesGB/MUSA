# Judge protocol v1.2: explicit hosted replacement

## State

Frozen development amendment for TASK-019. Hosted adapter acceptance passes;
no musical reliability or final-study adoption. Fresh pilot required.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[parent v1.1](judge-protocol-v1.1.md),
[bundle](../../benchmarks/judges/v1.2/protocol.json),
[freeze](../../benchmarks/judges/v1.2/freeze.json),
[hosted acceptance](../experiments/2026-11-06-hosted-judge-v1.2.md).

## Change and rationale

The user authorized completing PR #46 after the Gemini 3.8 service failures and
successful 3.5 Flash-Lite diagnostic. Select `gemini-3.5-flash-lite` explicitly
with requested revision of the same name and `thinkingLevel=minimal`, rather than
3.8's `low`. The requested identity is a mutable provider ID; retain returned
`modelVersion` on every attempt. The adapter chooses the endpoint from an exact
allowlist and rejects mismatched revisions/thinking settings. There is no automatic
fallback. Historical v1/v1.1 bundles and failures remain byte-identical.

V1.2 adds only `hosted_model` and amendment metadata to the v1.1 protocol. Prompts,
caption prompt, local/caption generation, rubrics, splits, preprocessing, seed,
retry limits, control counts/thresholds, metrics and no-paid-call authorization
are unchanged. The 120-second timeout and 768-output-token cap remain in force.
New protocol/model/decoding/source hashes invalidate old caches.

The original disabled-billing confirmation covers the same Google project. A
separate private evidence file binds its original attestation to the new exact
model and retains a parent evidence hash; it does not fabricate a new user review
or automated audit. The adapter verifies the exact evidence bytes, model/revision
and configured project before any request. Credentials remain in ignored `.env`,
loaded explicitly by uv. No billing change, spending or paid fallback is authorized.

## Optional candidates resolved for this PR

Music Flamingo 2601 is excluded from the current acceptance/pilot shortlist due
to incomplete pointwise JSON and unsupported native pairwise input. Audio Flamingo
3 remains a recorded pointwise development success but is excluded from pairwise
and the current full pilot shortlist because its locked processor accepts only
one clip per text conversation. Their adapters, weights outside Git, source/license
reviews and measured failures are retained. No larger output budget, audio
concatenation, processor bypass or preference synthesized from two ratings is
adopted. Reconsideration needs a new version and development checks before any
TASK-020 reliability tests. The three other pending local candidates are deferred;
registration does not require all candidates to pass TASK-019's three-family gate.

Local/caption family acceptance remains the recorded v1.1 Qwen development runs;
hosted acceptance is the new v1.2 run. This is not a claim that all three families
were rerun under one new configuration. TASK-020 must freeze exact configurations
and run fresh reliability controls before selecting any judge for final use.
