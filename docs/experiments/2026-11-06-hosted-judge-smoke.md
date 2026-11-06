# Hosted development smoke after account confirmation

## State

Recorded observations. TASK-019 remains blocked on real hosted acceptance.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[hosted adapter](../design/judge-hosted-execution.md),
[sanitized results](artifacts/judge-hosted-smoke-v1.1/results.json),
[PR #46](https://github.com/valeesGB/MUSA/pull/46).

## Question and reproducibility context

Can the hosted adapter produce a schema-valid real development judgment after
credential setup and a user-confirmed free-only account review? The user confirmed
Free tier in AI Studio and disabled billing in Google Cloud for the configured
project. The private evidence file records that confirmation and its date; this
is user attestation, not an automated account audit. Credentials and account
identifiers remain outside Git. The added smoke script binds the exact evidence
hash, project and frozen model identity before any request.

Used the existing isolated Python judge environment and v1.1 protocol, unchanged
prompts/decoding, the first development query and first opaque candidate sorted
by ID. Source, prompt, protocol, pool and manifest hashes and all three attempt
records are preserved in the sanitized artifact. Runtime manifests remain under
`output/judges/v1.1/hosted-development-smoke/`.

## Commands

From the repository root:

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv \
  uv run --no-sync --env-file .env python scripts/smoke_hosted_judge.py \
  --pool output/judges/v1/pools/pool.json \
  --output output/judges/v1.1/hosted-development-smoke
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv \
  uv run --no-sync pytest -q tests/test_judge_hosted.py \
  tests/test_judge_configuration.py tests/test_judge_runner.py
git diff --check
```

The script reads credentials through uv's explicit `--env-file` support. It
performs at most one pointwise and one pairwise request, each subject to the
frozen three-attempt limit, and stops after a failed mode. Reusing the output
directory preserves terminal failures; a deliberate future retry needs a new
output directory. No paid or alternative-model fallback exists.

## Outputs and observations

- Evidence gate passed using the dated user confirmation.
- Pointwise attempt 1: HTTP 503 after 65.804 seconds.
- Pointwise attempt 2: HTTP 503 after 7.217 seconds.
- Pointwise attempt 3: timeout after 120.251 seconds.
- Final state `failed`, no judgment; pairwise not attempted. Exit code 1.
- 25 targeted tests passed; CLI help and `git diff --check` passed.

## Interpretation and limits

These are provider/transport failures, not a schema-valid judgment or a musical
quality result. A 503 does not establish valid credentials, model entitlement or
model-side execution. No returned model version, token usage or cost receipt was
received. Disabled billing is user-confirmed, not independently measured here.
Keep TASK-019 blocked and PR #46 draft; retry bounded development smoke when the
service responds. No pilot or final study ran. No LaTeX changed.

## 503 investigation follow-up

[Sanitized diagnostic observations](artifacts/judge-hosted-smoke-v1.1/503-diagnostic.json):

- No HTTP_PROXY, HTTPS_PROXY or ALL_PROXY configured in the process environment.
- Authenticated GET of the same model metadata returned HTTP 200 in 0.226 seconds,
  JSON content, server header `scaffolding on HTTPServer2`.
- One diagnostic replay of the original audio payload timed out after 30.162
  seconds. One minimal text-only request to the same model timed out after 20.101
  seconds. Diagnostic limits differ from the frozen smoke; neither counts as
  acceptance. No automatic diagnostic retries or other-model requests were made.
- The production adapter deliberately discarded the original 503 error bodies;
  only status codes survived. The diagnostic transport attempted to capture
  sanitized error status/message and server headers, but the generation probes
  timed out without response bodies. The specific server error reason is unknown.

Inference: model metadata access and general connectivity work; generation is
unavailable or slow even without audio, so the observed failure is not specific
to audio preprocessing or judgment JSON parsing. Provider inference capacity or
service availability is the likely cause, but the account/backend-specific cause
cannot be established from the retained responses. A transparent network
intermediary cannot be ruled out solely from absent proxy environment variables.
The public AI Studio status page exposed no readable incident details through
this client, so no global outage is asserted.

Google's [API error reference](https://ai.google.dev/gemini-api/docs/api-errors)
describes 503 as temporary service overload/unavailability; the
[troubleshooting guide](https://ai.google.dev/gemini-api/docs/troubleshooting)
recommends exponential backoff for 429/503. This general guidance does not prove
the exact cause of these particular responses. Preserve terminal failures and
retry later into a new bounded smoke output directory. Persistent failures warrant
reviewing AI Studio account callouts and provider support with model/timestamps;
never send the key. No billing activation or frozen model substitution is implied.

## Alternative-model diagnostics

The user authorized other-model diagnostics and expanded the source comparison
to non-Google and paid products. Paid calls remain unauthorized. The same
user-confirmed billing-disabled Google project was used for these isolated probes;
production adapter gates/model selection and the frozen protocol were unchanged.
[Sanitized observations](artifacts/judge-hosted-smoke-v1.1/alternative-models.json)
retain exact errors, raw audio judgment, usage and model version.

- Gemini 2.5 Flash-Lite and 2.5 Flash each returned HTTP 404 in under 0.4 seconds.
  Their error messages say the models are no longer available to new users and
  recommend 3.5 Flash-Lite and 3.8 Flash respectively. The model-list endpoint
  still lists them; listing alone does not establish account entitlement.
- Gemini 3.5 Flash-Lite minimal text returned HTTP 200 in 1.038 seconds.
- One original development pointwise audio request to 3.5 Flash-Lite returned
  HTTP 200 / STOP and a strict schema-valid judgment in 1.813 seconds. The
  original v1.1 natural-language prompt/query/audio were retained; only requested
  model/revision and thinking level changed (`minimal`), with temperature 0,
  768 output tokens and a 30-second timeout. No retries, output repair or pairwise
  probe. This is diagnostic evidence, not production-adapter acceptance or
  musical-correctness validation.
- No non-Google inference ran: Mistral, OpenRouter and Hugging Face credential
  variables were absent. Public model inventories and official sources were
  inspected read-only; see the [alternatives comparison](../evaluation/hosted-judge-alternatives.md).

These observations show a working alternative and support a model-specific
availability problem rather than complete API/network failure. They do not
identify Gemini 3.8's exact server-side reason. A replacement still requires a
versioned protocol/adapter amendment, model-bound evidence and fresh acceptance
and pilot; TASK-019 and PR #46 remain blocked/draft. Search for paid options is
not permission to incur charges. No LaTeX or production implementation changed.
