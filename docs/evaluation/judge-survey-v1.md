# Judge survey and pilot shortlist v1

## State

Verified source comparison and research recommendation, 2026-11-06. No MUSA judge results or final adoption. Source details and dated official links belong to the three registered family notes below.

## Updated

2026-11-06.

## Related records

[TASK-015](../tasks/TASK-015-judge-survey.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md), [evaluation index](index.md).

## Comparison and shortlist

| Family | Pilot candidate and exact identity | Music/input evidence | Access, resources and expected charge | Disposition |
| --- | --- | --- | --- | --- |
| Local audio | Qwen2-Audio-7B-Instruct `0a095220c30b7b31434169c3086508ef3ea5bf0a` | MusicCaps evaluation; 16 kHz, 30 s processor window, 8,192 text positions | Apache-2.0, public; 16.79 GB weight files; one A6000 proposed, actual fit TODO; zero provider charge, compute unmeasured | First local pilot |
| Local audio reserve | Audio Flamingo 3 HF `7d4bae64ee29878af6504ae6f6bb3e40492838ad` | Music tasks, 16 kHz/30 s windows, 10 min documented | Noncommercial research terms; 33.39 GB weight files; A100 80 GB reference is not a minimum; runtime TODO | Reserve, optional after first pilot |
| Local audio reserve | Qwen2.5-Omni-7B `ae9e1690543ffd5c0221dc27f79834d0294cba00` | MusicCaps and music categories; 16 kHz, 300 s configured window | Apache-2.0; 22.36 GB weight files; audio-only VRAM TODO; zero provider charge | Reserve due runtime complexity |
| Hosted audio | Gemini `gemini-3.8-flash` stable service ID | Official music/non-speech input documentation; 20 MB inline, 9.5 h general audio limit; proposed study <=30 s | Proprietary service; documented Standard free tier, project quota/billing entitlement TODO; no GPU; $0 calls only with enforceable access evidence | Conditional hosted pilot; alias is not immutable |
| Hosted comparator | GPT-Audio-1.5 `gpt-audio-1.5` | Audio input; music-specific judging and exact upload limit TODO | Proprietary; free tier unsupported; audio input $32/M tokens, text input/output $2.50/$10/M | Excluded from execution under $0 authorization |
| Caption + text | Qwen2-Audio above → Qwen2.5-7B-Instruct `a09a35458c702b33eeacc393d103063234e8bc28` | Query-independent music captions → text rubric; only stated caption evidence | Apache-2.0; sequential 7B models on A6000 proposed; zero provider charge, actual runtime TODO | First caption pilot; shares captioner lineage with local audio |
| Caption alternatives | LP-MusicCaps, MU-LLaMA, MusiLingo; exact known revisions in source note | Music-specific caption/QA; LP drops incomplete final 10 s windows | Conflicting/composite noncommercial licenses, extra artifacts and old runtime requirements | Excluded from first pilot; unresolved input/license details |
| Text reserve | Phi-4-mini-instruct `cfbefacb99257ffa30c83adab238a50856ac3083` | CLAIR-A implementation example, no music relevance validation | MIT; about 7.6 GB two-byte weight arithmetic, actual allocation TODO | Reserve only |

## Source and feasibility audit

- [Local models](../literature/judge-local-models-2026-11-06.md) owns official pinned cards/configurations, license checks, size accounting and workstation inventory.
- [Hosted models](../literature/judge-hosted-models-2026-11-06.md) owns dated provider limits, prices, drift and zero-charge gate. Gemini's stable ID is weaker than an immutable checkpoint; no key or account entitlement is established.
- [Caption models](../literature/judge-caption-models-2026-11-06.md) owns primary papers, repository revisions, composite licenses, text-judge identities and information-loss controls.

The two A6000 GPUs and adequate disk/RAM support testing the first candidates; runtime feasibility is unmeasured. Local monetary API cost is zero; electricity, hardware and time are not quantified. Hosted budget authorized by the user is exactly zero. Documentation pricing does not prove a supplied key cannot incur charges. No hosted smoke call may run without a verified free-only gate.

Do not use CLAP retrieval similarity as an independent judge. Do not adopt speech transcription as sufficient instrumental-music evidence. Caption fluency cannot recover omitted audio properties; do not combine caption and direct-audio production-usability judgments. No candidate is validated for exact BPM/key or human agreement. All final selection depends on the frozen protocol and pilot controls in TASK-016/020; reserve models are not automatic fallbacks.

## Self-hosted test matrix extension — 2026-11-06

The user requested adding the following five models to the test matrix. This
extends candidate coverage; it does not change the frozen v1/v1.1 model identities,
prompts, retrieval settings or completed results. Three remain **pending local
tests**; Music Flamingo and Audio Flamingo 3 now have
[development observations](../experiments/2026-11-06-flamingo-development.md), with
no candidate adoption. Audio Flamingo 3 was already a survey reserve above; this row makes its
requested test coverage explicit rather than creating a second candidate.

| Candidate / exact repository | Reason for inclusion | Revision and access preparation | Local development checks | Pilot reliability controls |
| --- | --- | --- | --- | --- |
| Music Flamingo 2601 — `nvidia/music-flamingo-2601-hf` | Music-specific captions and QA over instrumentation, timbre, harmony and structure | Revision `6b5be086d52f65a1e204cb0faf70bf54e2741ecd`; linked license limits use to academic purposes; separate locked Transformers 5.6.0/Torch 2.6.0 runtime. [Official card](https://huggingface.co/nvidia/music-flamingo-2601-hf) | Measured: 15.67 GiB peak allocated, 50.253 s generation; pointwise truncated JSON rejected, pairwise native processor rejects two clips; unchanged terminal resume | Not adopted; development blockers precede TASK-020 |
| Audio Flamingo 3 — `nvidia/audio-flamingo-3-hf` | General speech, sound and music understanding; existing independent-family reserve | Existing surveyed revision `7d4bae64ee29878af6504ae6f6bb3e40492838ad`; noncommercial research terms; separate locked native runtime tested; original survey documented in the [local source audit](../literature/judge-local-models-2026-11-06.md). [Official card](https://huggingface.co/nvidia/audio-flamingo-3-hf) | Measured: 15.64 GiB peak allocated, 14.454 s generation; schema-valid pointwise, pairwise native processor rejects two clips; unchanged terminal resume | Not adopted; pairwise blocker and shared Music Flamingo/Qwen lineage remain explicit |
| Qwen3-Omni Thinking — `Qwen/Qwen3-Omni-30B-A3B-Thinking` | Audio reasoning with text output; comparison against the existing Qwen2-Audio baseline | Immutable revision TODO; Apache-2.0; memory/attention/runtime audit TODO. [Official card](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Thinking) | Pending: load/VRAM, pointwise, pairwise, schema/failure accounting, resume | Pending; shared Qwen lineage must remain explicit |
| Step-Audio-R1 — `stepfun-ai/Step-Audio-R1` | Reasoning over speech, environmental sounds and music | Immutable revision TODO; Apache-2.0; gated weight access, custom code and runtime review TODO. [Official card](https://huggingface.co/stepfun-ai/Step-Audio-R1) | Pending: load/VRAM, pointwise, pairwise, schema/failure accounting, resume | Pending; separate model-family comparison |
| Nemotron 3 Nano Omni — `nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16` | General audio reasoning with music/ambient-sound encoder extensions | Immutable revision, weight-license review and runtime audit TODO; local execution is distinct from the OpenRouter free endpoint. [Official architecture and weight reference](https://docs.nvidia.com/nemotron/nightly/nemotron/omni3/architecture.html) | Pending: load/VRAM, pointwise, pairwise, schema/failure accounting, resume | Pending; NVIDIA/audio-encoder lineage must remain explicit |

Use the existing Qwen2-Audio direct judge and Qwen2-Audio → Qwen2.5 caption pipeline
as format-verified references, with [actual development evidence](../experiments/2026-11-06-structured-judge-smoke.md).
Their musical reliability remains unvalidated. The hosted candidates and measured
diagnostics remain in the [hosted alternatives](hosted-judge-alternatives.md) and
[hosted smoke record](../experiments/2026-11-06-hosted-judge-smoke.md).

Before executing a new row, pin its weights, review license/input support, lock an
isolated `uv` runtime and version its adapter/configuration without rewriting the
frozen bundles. Start with batch size one and short development loops; preserve
whole audio and explicit unsupported-input failures. Measure actual peak VRAM and
latency on the two RTX A6000 GPUs; model size does not establish fit and the cards
do not form a single automatic memory pool. Do not download weights or claim GPU
acceptance merely from registration.

Development coverage must include schema-valid pointwise and pairwise output,
exact query/candidate binding, timeout/malformed/missing-audio failures and
cache/resume identity. TASK-020 owns the subsequent frozen repeat/order-swap,
negative/identity/leakage controls, abstention/coverage reporting and go/no-go
decision. No new pilot/final inference or human-agreement claim follows from
this matrix addition; no paid hosted calls are authorized.

## TASK-019 disposition — 2026-11-06

[V1.2 amendment](judge-protocol-v1.2.md) completes hosted adapter acceptance using
explicit Gemini 3.5 Flash-Lite/minimal; [real evidence](../experiments/2026-11-06-hosted-judge-v1.2.md).
Gemini 3.8 failures remain historical. Music Flamingo is excluded from the current
shortlist; Audio Flamingo 3 retains pointwise evidence but is excluded from
pairwise and the full current pilot shortlist. Both require versioned remediation
before reconsideration. The other three pending local candidates are deferred;
no further weights or inference are required for TASK-019's working three-family
adapter gate. No reliability adoption or pilot/final authorization is implied.
