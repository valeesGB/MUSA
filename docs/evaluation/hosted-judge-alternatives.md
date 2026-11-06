# Hosted audio judge alternatives

## State

Proposed alternatives, researched 2026-11-06 at the user's request, including paid
products. This is not model adoption or authorization for paid inference. The
frozen study still uses Gemini 3.8 Flash; hosted acceptance remains unmet.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[current survey](judge-survey-v1.md),
[actual alternative-model probes](../experiments/2026-11-06-hosted-judge-smoke.md#alternative-model-diagnostics).

## Purpose and content

Find alternatives accepting audio and returning semantic judgments, rather than
speech transcription alone. Prices below are published rates, not measured costs
or directly comparable audio-token units. None establishes relevance accuracy on
FSLD. No non-Google credentials were present in the execution environment.

| Candidate / access | Published cost | Fit and limitations |
| --- | --- | --- |
| NVIDIA Nemotron 3 Nano Omni 30B A3B Reasoning, OpenRouter exact `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` endpoint | Zero prompt/completion pricing; free endpoint is rate limited | Audio input and text output. NVIDIA documents music and ambient-sound encoder extensions. No enforced JSON schema on this OpenRouter endpoint; strict local validation remains necessary. Actual access/quality untested. |
| Qwen3.8 Omni Flash, Alibaba or OpenRouter | OpenRouter lists $0.15/M input tokens and $0.47/M output tokens; confirm actual audio metering with chosen provider | Audio input, text output and structured outputs listed. Promising paid diagnostic candidate; no observed judgments. |
| Mistral Voxtral Small `voxtral-small-2507`, direct Mistral | Model page lists $0.004/min audio, $0.10/M input text tokens and $0.40/M output text tokens | Audio instruction model with structured outputs. Training/evaluations emphasize speech, so instrumental-music suitability needs development controls. Mistral has API Free mode, but this model's free entitlement for a particular account is unverified. |
| OpenAI `gpt-audio-1.5`, direct API | $32/M input audio tokens; $2.50/M input text tokens; $10/M output text tokens. Audio output, unnecessary here, costs $64/M tokens | Audio input/text output available. Structured outputs are not supported; strict parsing can fail. No free API tier. Musical-judgment usefulness untested. |

Primary sources, checked 2026-11-06:

- [OpenRouter NVIDIA model page](https://openrouter.ai/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free),
  [NVIDIA audio architecture](https://docs.nvidia.com/nemotron/nightly/nemotron/omni3/architecture.html),
  [free-model access/rate limits](https://openrouter.ai/collections/free-models/).
- [OpenRouter Qwen model/pricing/features](https://openrouter.ai/qwen/qwen3.8-omni-flash),
  [Alibaba pricing by region](https://www.alibabacloud.com/help/en/model-studio/model-pricing).
- [Mistral Voxtral Small model and pricing](https://docs.mistral.ai/models/voxtral-small-25-07),
  [Mistral API Free mode and limits](https://help.mistral.ai/en/articles/698531-why-am-i-hitting-api-rate-limits-and-how-do-i-increase-them).
- [Official OpenAI model capabilities and pricing](https://developers.openai.com/api/docs/models/gpt-audio-1.5).

OpenRouter's public `/api/v1/models` inventory was queried read-only and filtered
for audio inputs and zero pricing. It lists NVIDIA's exact free endpoint plus
`stealth/crouton-alpha`. The latter's provider is anonymous, so it cannot be
assumed to be non-Google and is a poor candidate for traceable research identity.
Do not use a random/free router or paid fallback in a frozen comparison.
Free NVIDIA endpoint terms include logging and exclude confidential/personal
data; review uploaded FSLD inputs and provider terms before use.

Hugging Face's [provider pricing](https://huggingface.co/docs/inference-providers/en/pricing)
lists small monthly free credits and purchased credits for extra usage. This is
not itself evidence that a suitable hosted audio model is available, or that the
account has enforceable zero-charge settings. Do not treat credits alone as
equivalent to the project's required account review.

## Proposed next steps and open questions

Prioritize the exact NVIDIA free endpoint for a non-Google development smoke
after key/account setup. If a paid comparison is authorized with a concrete
budget, Qwen Omni is a candidate based on its listed audio and structured-output
capabilities; Voxtral and GPT-Audio-1.5 add independent model families. These are
recommendations for testing, not a measured quality ranking.

The Gemini 3.5 Flash-Lite diagnostic succeeded, but adopting it or another model
requires a versioned protocol/configuration amendment, adapter support, new
model-bound evidence and fresh development/pilot acceptance. Do not rewrite
historical Gemini 3.8 failures or mark TASK-019 done based on diagnostic calls.
TODO: provider credentials, actual entitlement, cost measurements for the exact
request mix, pinned/versioned identity and musical-relevance controls.
