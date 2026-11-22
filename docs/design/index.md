# Design

## State

Implemented contracts and technical proposals; execution plans live in roadmaps/tasks and outcomes in experiments.

## Updated

2026-11-05.

## Notes


| Note | Purpose | State |
| [Lexical/fusion v1](lexical-fusion-v1.md) | Exact catalog BM25 and complete eligible RRF ranks | Adopted; implementation verified |
| --- | --- | --- |
| [Generated analysis v1](generated-analysis-v1.md) | Original descriptor/scoring cache, review import and frozen label transitions | Implemented; diagnostic verification only |
| [Generated listening package v1](generated-listening-v1.md) | Blinded 48-clip census export, response validation and gated conversion | Prepared and verified; no responses acquired |
| [Retrieval reproduction and report](retrieval-reproduction-v1.md) | End-to-end extraction, transfer, query, evaluation and roadmap assessment | Implemented workflow; final scaling evidence pending |
| [Dense retrieval v1](dense-retrieval-v1.md) | Resumable extraction, portable import and exact cosine API | Implemented; evidence in TASK-006 |
| [CLAP encoder v1](clap-candidate-v1.md) | Pinned encoder, deterministic preprocessing and portable compatibility protocol | Adopted; GPU/CPU compatibility verified |
| [Acoustic descriptors v1](acoustic-descriptors-v1.md) | CPU preprocessing, measurements, cache and batch artifacts | Confirmed baseline |
| [Retrieval contracts v1](retrieval-contracts-v1.md) | Queries, responses, provenance and portable extraction validation | Confirmed interface; verified under TASK-003 |
| [Multimodal retrieval](multimodal-retrieval.md) | Offline library and online retrieval architecture, figure links, open choices | Proposed; retrieval not implemented/evaluated |

## Related records

[Knowledge base](../README.md), [context](../context.md), [RM-001](../roadmaps/RM-001-multimodal-retrieval.md).

- [Engine and JSON CLI v1](engine-cli-v1.md): public API, validated inputs, strict ranking and failure behavior (implemented).

- [Benchmark-aligned classifier interfaces](benchmark-classifiers-v2.md): proposed compatible outputs and software readiness; generated-sound labeling/validation later. No replacement model is implemented by this plan.

- [Generated contracts v1](generated-contracts-v1.md) — implemented standalone identities, evidence/state rules and portable bundle format.

- [Audio generation v1](audio-generation-v1.md) — pinned runtime, atomic runner and resume/smoke reproduction; software and five-request real smoke verified; musical accuracy unassessed.

- [Prompt coherence v1](prompt-coherence-v1.md): implemented sidecar semantics,
  descriptive deviations/ranks and bounded pinned-CLAP timbre scoring (TASK-038).

- [Expanded local release](generated-release-v1.md): versioned 192-slot collection, portable packaging and inference-free replay.

- [REAPER MCP integration design v1](reaper-mcp-integration-v1.md): macOS REAPER 7.84 candidate audit, excluded non-Lua approaches, frozen `xDarkzx/Reaper-MCP` (`525b62ca`) 18-tool profile and MUSA–REAPER interface contract (confirmed under `TASK-059`).

- [REAPER MCP reproduction guide v1](reaper-mcp-reproduction-v1.md): clean-machine dual-MCP setup, pinned commits, client config rendering, verification commands, upstream quirks and future custom-MCP plan (`TASK-062`).

- [Query planner and lightweight composition engine design v1](query-planner-composition-v1.md): frozen Pydantic v2 `ArrangementPlan` and `CompositionTimeline` contracts, provider-agnostic OpenAI-compatible HTTP planner protocol, playrate-aware selection formula, bar-grid tiling/trimming rules, default role mix table, and `TASK-061` REAPER handoff linkage (`TASK-064`).

- [Query planner and lightweight composition engine reproduction guide v1](query-planner-composition-reproduction-v1.md): clean-machine setup, offline/stdio tests, live `musa-compose` interactive demo commands (`openai` and `mock` backends), and scope boundaries (`TASK-068`).
