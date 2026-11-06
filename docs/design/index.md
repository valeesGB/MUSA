# Design

## State

Implemented contracts and technical proposals; execution plans live in roadmaps/tasks and outcomes in experiments.

## Updated

2026-11-05.

## Notes

| Note | Purpose | State |
| [Lexical/fusion v1](lexical-fusion-v1.md) | Exact catalog BM25 and complete eligible RRF ranks | Adopted; implementation verified |
| --- | --- | --- |
| [Retrieval reproduction and report](retrieval-reproduction-v1.md) | End-to-end extraction, transfer, query, evaluation and roadmap assessment | Implemented workflow; final scaling evidence pending |
| [Dense retrieval v1](dense-retrieval-v1.md) | Resumable extraction, portable import and exact cosine API | Implemented; evidence in TASK-006 |
| [CLAP encoder v1](clap-candidate-v1.md) | Pinned encoder, deterministic preprocessing and portable compatibility protocol | Adopted; GPU/CPU compatibility verified |
| [Acoustic descriptors v1](acoustic-descriptors-v1.md) | CPU preprocessing, measurements, cache and batch artifacts | Confirmed baseline |
| [Retrieval contracts v1](retrieval-contracts-v1.md) | Queries, responses, provenance and portable extraction validation | Confirmed interface; verified under TASK-003 |
| [Multimodal retrieval](multimodal-retrieval.md) | Offline library and online retrieval architecture, figure links, open choices | Proposed; retrieval not implemented/evaluated |

## Related records

[Knowledge base](../README.md), [context](../context.md), [RM-001](../roadmaps/RM-001-multimodal-retrieval.md).

- [Engine and JSON CLI v1](engine-cli-v1.md): public API, validated inputs, strict ranking and failure behavior (implemented).

- [Judge contracts v1](judge-contracts-v1.md): strict three-family schemas, provenance, payload blinding and cache/resume specification; synthetic validation complete.

- Judge execution: [local](judge-local-execution.md), [hosted](judge-hosted-execution.md), [caption](judge-caption-execution.md); implemented, real smoke acceptance pending.

- [Flamingo development adapter v1](judge-flamingo-development-v1.md): separate pinned native runtime, license review and development-only configuration.
