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
