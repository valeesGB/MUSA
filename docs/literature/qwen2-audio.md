# Qwen2-Audio

## State

Verified source summary, 2026-11-06: arXiv metadata/abstract and official repository
checked. Local direct-audio candidate; no checkpoint adopted or executed.

## Updated

2026-11-06.

## Reference

- Title: *Qwen2-Audio Technical Report*.
- Authors: Yunfei Chu, Jin Xu, Qian Yang, Haojie Wei, Xipin Wei, Zhifang Guo,
  Yichong Leng, Yuanjun Lv, Jinzheng He, Junyang Lin, Chang Zhou, Jingren Zhou.
- Year: 2024; submitted 2024-07-15, arXiv:2407.10759.
- [Report](https://arxiv.org/abs/2407.10759),
  [DOI](https://doi.org/10.48550/arXiv.2407.10759),
  [official implementation](https://github.com/QwenLM/Qwen2-Audio).
- Citation key: `chu2024qwen2audio` (proposed; not in manuscript bibliography).

## Relevant findings and limits

The report describes audio analysis with audio plus text instructions and a
separate voice-chat mode. The official repository provides pretrained and chat
models and inference examples.

This supports surveying a local audio-input adapter. Audio understanding and
instruction following do not establish reliable music relevance scoring. No MUSA
VRAM, latency, music-judging accuracy or two-GPU feasibility has been measured.
The survey must pin a model revision, verify its license and preprocessing, and
compare alternatives before adoption; this seed is not a current-best claim.

## Open questions

- [TASK-015](../tasks/TASK-015-judge-survey.md): verify candidate versions,
  music evidence and practical resource requirements.

## Related records

[Literature index](index.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md).
Manuscript integration: TODO after study evidence.
