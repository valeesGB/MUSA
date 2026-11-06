# Hosted direct-audio judge candidates

## State

Dated official-documentation survey; proposed MUSA use, no judge adopted or
executed. Accessed 2026-11-06. No inference requests, paid calls, audio uploads,
account inspection or credential inspection were performed. Documentation access
establishes neither account entitlement nor music-judgment quality.

## Updated

2026-11-06.

## Related records

[TASK-015](../tasks/TASK-015-judge-survey.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[Gemini seed summary](gemini-audio-understanding.md), [source index](index.md).
Manuscript integration: TODO after empirical evidence.

## Official sources and retrieval

These are provider-authored living documents, with no DOI; proposed citation keys
are `googleGeminiHostedSurvey20261106` and `openaiAudioHostedSurvey20261106`.
Google AI for Developers is the author of G1–G6; OpenAI is the author of O1–O4.
Publication dates are TODO unless noted below.

- G1: [Audio understanding](https://ai.google.dev/gemini-api/docs/audio).
- G2: [Gemini 3.8 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash), page identifies September 2026 update.
- G3: [Pricing](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.8-flash).
- G4: [Model versions and deprecations](https://ai.google.dev/gemini-api/docs/models#model-versions).
- G5: [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits).
- G6: [Gemini API Additional Terms](https://ai.google.dev/gemini-api/terms), effective March 23, 2026.
- O1: [GPT-Audio-1.5 model](https://developers.openai.com/api/docs/models/gpt-audio-1.5).
- O2: [GPT-Audio model](https://developers.openai.com/api/docs/models/gpt-audio).
- O3: [Audio in Chat Completions](https://developers.openai.com/api/docs/guides/audio-chat-completions).
- O4: [Data controls](https://developers.openai.com/api/docs/guides/your-data).

All listed pages were opened/read. Web retrieval rejects Google's Markdown content
type; read-only `curl -sSL --fail --max-time 30 URL -o /tmp/FILE.md` successfully
retrieved G1–G6 from the listed official URLs. Temporary copies are outside Git.
The OpenAI Docs skill guided O1–O4 source selection. Pages may change after this
survey; values below are dated observations, not permanent guarantees.

## Comparison matrix

| Candidate / provider | Music and non-speech evidence | Input and version limits | Access, licensing and cost | Proposed disposition |
| --- | --- | --- | --- | --- |
| `gemini-3.8-flash` / Google Gemini Developer API | G1 explicitly covers non-speech sounds and emotion detection in music. This supports investigating music input, not reliable tempo/key or retrieval relevance scoring. | G2: audio input, text output; 1,048,576 input and 65,536 output tokens. Stable ID, September 2026 update. G4 says stable models usually do not change, which is weaker than immutable weights; avoid `gemini-flash-latest`. | Proprietary hosted service under G6; no downloadable checkpoint/license. G3 Standard input/output free tier; paid $0.75/$3.75 per million tokens through Dec 31, 2026, then $1.50/$7.50. Output includes thinking. G5 actual free RPM/TPM/RPD are project-specific; entitlement TODO. | First hosted pilot candidate only if a verified unpaid project and lawful upload permissions exist. No local GPU needed. |
| `gpt-audio-1.5` / OpenAI | O1/O3 establish audio input and text/audio responses, with voice-oriented documentation. Music-specific judging evidence remains TODO. | O1: 128,000 context, 16,384 output; only undated ID listed, no dated snapshot shown. Structured output unsupported. O3 recommends Chat Completions for audio. Exact upload duration/size limits TODO. | Proprietary API. O1: free tier unsupported; per million audio input/output $32/$64, text $2.50/$10. No free entitlement established. | Exclude from zero-charge execution; retain as capability/cost comparator. |
| `gpt-audio` / OpenAI | O2 documents general audio modality; music relevance validation TODO. | O2 lists dated `gpt-audio-2025-08-28` as deprecated. Do not assume old snapshot remains usable or alias provides immutable replay. | Proprietary hosted service; O2 free tier unsupported. | Exclude: deprecated snapshot and no established zero-charge route. |

G1 also specifies WAV, MP3, AIFF, AAC, OGG Vorbis, FLAC and other MIME formats;
20 MB maximum total inline request size, Files API for larger inputs, up to
9.5 hours audio per prompt, 32 tokens/second and multichannel input combined to
mono. Its resolution wording is “Downsampled to 16 Kbps”; preserve that source
wording rather than silently interpreting it as a sample-rate specification.
Stereo production-quality judgments consequently need particular caution.
These are general API limits; TASK-016 must set a much smaller, consistent loop
presentation protocol and validate model-specific compatibility.

## Privacy and rights

G6 generally permits unpaid input/output use for improvement and human review,
but expressly applies paid-service data handling to EEA/Swiss/UK users even for
unpaid quota. Paid handling excludes improvement use while retaining limited
safety logging; duration is unspecified here (TODO). Separately, G6 requires
Paid Services for API Clients made available to users in those regions. A private
research runner must not be treated as permission to distribute an unpaid client.
Regional/account eligibility and intended deployment remain TODO before use.

O4 states API data are not used for training by default and abuse logs may retain
content up to 30 days with exceptions. Zero Data Retention needs eligibility;
`store=false` does not itself eliminate abuse logging. No special retention
entitlement was checked. Both providers receive audio off-machine. Before uploads,
verify each selected FSLD item's license/attribution and rights to submit it;
public download availability is insufficient. Keep participant data out of prompts.
Service terms are not open-weight model licenses.

## Zero-charge pilot gate and budget assumptions

**Proposed hosted shortlist: Gemini 3.8 Flash only, conditionally.** Free-tier
pricing is documented; actual access is unverified. A safe execution contract must
require an unpaid project, a key supplied outside Git, read-only confirmation of
model eligibility and current quota, and no billing activation, credit purchase,
paid fallback, tools, grounding or automatic model substitution. Never print keys.
A trial credit on a billed project is not assumed to guarantee zero charges.
If the free route is unavailable or incompatible with regional/use terms, record
hosted execution as blocked/excluded; continue local families without spending.

For planning only, 20 pointwise calls, each with one 10-second clip, total 200
seconds / approximately 6,400 audio tokens using G1. With assumed 1,000 prompt and
500 total output/thinking tokens per call, G3's paid Standard counterfactual is
(26,400 × $0.75 + 10,000 × $3.75)/1,000,000 = **$0.0573** through Dec 31.
This is not an authorized budget or measured bill. Free execution target is **$0**;
quotas, retries, thinking consumption and failures must be recorded and capped.
The call count and durations are illustrations, not adopted sample sizes.

For OpenAI, estimate with actual counted audio tokens only:
`32 * audio_input_tokens / 1e6 + 2.5 * text_input_tokens / 1e6 + 10 * text_output_tokens / 1e6`
for text-only judgments on O1. Do not apply Gemini's audio token conversion to
OpenAI. No audio output is needed for judging. Pricing comparison alone does not
justify a paid pilot.

## Reproducibility and exclusions

G4 marks 2.5 Flash deprecated with automatic routing to 3.5 Flash-Lite on
December 1, 2026; 2.5 Pro routes to 3.8 Flash. Exclude these legacy names and
`latest` aliases from new runs. Stable service names still lack downloadable
weights and permanent availability. Capture requested/returned model identity,
UTC time, endpoint, SDK/version, audio hash, preprocessing, prompt/rubric hashes,
all generation settings, usage, quota failures and raw text response. Validate
JSON locally and retain invalid responses as failures; never silently repair
judgments or replace providers. Repeated judgments and order controls test
reliability; they cannot establish immutable replay.

Speech transcription, TTS and live voice conversation are excluded as primary
judges: they do not provide the required evidence of music-loop semantic fit.
Neither provider's documentation validates MUSA scoring accuracy. Exact BPM/key
remain deterministic catalog/descriptor checks, separate from perceived fit.

TODO for TASK-016: account/region audit without exposing credentials; selected
item rights; exact decoding/preprocessing; free quota snapshot; model-specific
input smoke test under zero-charge gate; rubric, sample size and acceptance
thresholds; immutable alternatives if stronger replay is required.
