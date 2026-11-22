# Experiments and verification

## State

Dated records of commands and observations. No retrieval benchmark has been run
under RM-001; proposed metrics and comparisons live in evaluation.

## Updated

2026-11-05.

## Notes
- [RM-009 E2E composition case study](2026-11-22-query-planner-composition-case-study.md): TASK-068 live single-prompt -> QueryPlanner (mock fixture) -> 400-loop CLAP+BM25 retrieval -> CompositionEngine -> macOS REAPER 7.84 multi-section session, frozen-track revision, and negative control.
- [Compose CLI and MCP wiring verification](2026-11-22-compose-cli-mcp.md): TASK-067 offline `musa-compose` CLI dry-run, interactive listen-and-revise loop, and live `stdio` `musa_compose_plan` MCP round-trip verification.
- [Composition engine verification](2026-11-22-composition-engine.md): TASK-066 offline playrate selection, bar-grid tiling/trimming, default role mix, and strict error preservation tests (`4/4` new tests, `14/14` combined).
- [LLM query planner verification](2026-11-22-llm-query-planner.md): TASK-065 offline planner, bounded repair retry, revision freeze, catalog guard, and API-key redaction tests (`5/5` passed).
- [Composition contracts verification](2026-11-22-composition-contracts.md): TASK-064 offline Pydantic v2 contract tests and full-suite regression verification.
- [Qualitative REAPER MCP case study](2026-11-21-reaper-case-study.md): TASK-062 end-to-end 3-track real FSLD arrangement and bass-track revision swap in macOS REAPER 7.84 with saved retrieval receipts and `.rpp` snapshots.
- [Dual-MCP REAPER integration verification](2026-11-21-reaper-mcp-integration.md): TASK-061 live macOS REAPER 7.84 dual-MCP multi-track FSLD WAV placement, BPM playrate alignment, undo reversal, and failure-mode checks.
- [MUSA retrieval MCP verification](2026-11-21-musa-retrieval-mcp.md): TASK-060 offline unit and stdio MCP round-trip verification (`4` new MCP tests, `344` full-suite tests passing).
- [REAPER MCP candidate audit](2026-11-21-reaper-mcp-audit.md): TASK-059 source and live macOS REAPER 7.84 sandbox checks across Lua-bridge candidates, `reapy`/OSC exclusions, and frozen `xDarkzx/Reaper-MCP` (`525b62ca`) 18-tool selection.
- [RM-007 controlled synthetic retrieval](2026-11-21-rm007-controlled-synthetic-retrieval.md): CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS on 250 controlled synthetic clips, effect-only AP, same-seed win/tie/loss, and portable replay.
- [RM-007 controlled synthetic corpus audit](2026-11-21-rm007-controlled-synthetic-corpus.md): 375 CPU-synthesized clips, dev rerender & effect fixtures, WAV/PCM hashes, and cleared scoring gates.
- [RM-006 instrument/effect retrieval](2026-11-19-rm006-instrument-effect-retrieval.md): model comparison, confusion analysis and portable replay.
- [Expanded RM-005 retrieval](2026-11-18-rm005-expanded-retrieval.md) records the 128-clip rerun and deeper recall cutoffs.
- [RM-005 retrieval alternatives](2026-11-18-rm005-retrieval-alternatives.md): three model runs, full-ranking AP, paired differences and replay.
- [Single-instrument retrieval](2026-11-18-single-instrument-retrieval.md): held-out prompt-target results, full rankings and replay.
- [RM-006 corpus audit](2026-11-19-rm006-instrument-effect-corpus.md): 800 attempts, WAV/PCM verification and scoring gates.
- [Single-instrument generation](2026-11-18-single-instrument-generation.md): 96 generated clips and technical audit.

- [Generated collection](2026-11-09-generated-collection.md): TASK-032 full collection audit, replay verification and immutable snapshot; independent semantic validation pending.
- [Listening preparation](2026-11-09-listening-preparation.md): TASK-035 real 48-clip blinded package and synthetic conversion/import verification; no labels acquired.


| Note | Purpose | State |
| [BM25/fusion](2026-11-05-bm25-fusion.md) | Formula, all-eligible ranks and real proxy repeatability | Recorded verification |
| --- | --- | --- |
| [Automatic generated assessment](2026-11-09-generated-assessment.md) | Deterministic 48-attempt technical report, source preservation and tests | Recorded observations |
| [Generated analysis](2026-11-09-generated-analysis.md) | TASK-031 offline checks and five real diagnostic clips | Recorded software acceptance; no classifier validation |
| [Dense retrieval](2026-11-05-dense-retrieval.md) | Real 400-loop GPU extraction, resume/cache reuse and copied CPU exact search | Recorded TASK-006 acceptance; no semantic relevance claim |
| [CLAP GPU acceptance](2026-11-05-clap-gpu-validation.md) | Two GPU runs, both-GPU readiness, portable CPU checks | Recorded acceptance; encoder settings adopted |
| [CLAP validation](2026-11-05-clap-validation.md) | Candidate environment, CPU smoke and portable checks | Recorded CPU development checks; final acceptance in GPU record |
| [Acoustic descriptors](2026-11-05-acoustic-descriptors.md) | Two complete proxy passes, cache and numerical verification | Recorded observations; no musical accuracy claim |
| [Retrieval contracts](2026-11-05-retrieval-contracts.md) | Query/result round trips, artifact rejection and local audited adapter | Recorded verification; no retrieval performance claims |
| [FSLD catalog audit](2026-11-05-fsld-catalog-audit.md) | Identity, annotations, corrections and versioned evaluation eligibility | Recorded audit; musical correctness unvalidated |
| [FSLD download and integrity](2026-11-05-fsld-download.md) | Download commands, measured counts/checksums and integrity limits | Recorded run; does not validate annotation correctness |
| [Documentation reorganization](2026-11-05-docs-reorganization.md) | Migration map, preservation review and navigation checks | Completed documentation verification; no research measurements |

## Related records

[Knowledge base](../README.md), [evaluation proposals](../evaluation/index.md),
[task registry](../tasks/index.md), [experiment template](../templates/experiment.md).

- [Strict filter verification](2026-11-05-strict-filters.md): recorded observations; 147 tests and read-only proxy constraint checks.

- [Full library](2026-11-05-full-library-evaluation.md): recorded observations; 175 tests, 9,486-loop coverage, explicit failure accounting for 0-frame loop, all five ablations and 2,450 timed retrieval samples.
- [Benchmark freeze verification](2026-11-05-benchmark-freeze.md): 28 validated
  requests, executable ablations/metric helpers and hash lock; no retrieval results.

- [Engine/CLI verification](2026-11-05-engine-cli.md): 161 tests and exact real CPU Python/CLI equality (recorded observations).
- [Frozen proxy evaluation](2026-11-05-proxy-evaluation.md): recorded observations; 175 tests, 400-loop coverage, all five ablations and 2,450 timed retrieval samples.

- [Experimental musical-role interface](2026-11-09-screening-interface.md) — recorded software verification; no classifier-quality claim.
- [Generated-audio protocol proposal checks](2026-11-09-generation-protocol-draft.md) — recorded planning/software checks; final protocol and annotation resources unresolved.
- [Generated-audio protocol v1 freeze verification](2026-11-09-generation-protocol-finalization.md) — frozen plan/protocol checks; annotation resources deferred, validation pending.

- [Generated contracts](2026-11-09-generated-contracts.md): schema, evidence/history and frozen-plan software verification; no generation or annotation acquisition.

- [Generated bundle contract verification](2026-11-09-generated-bundle-contracts.md) — preserved PR #75 software evidence for the record-bundle API.

- [Audio generation runner](2026-11-09-audio-generation.md) — offline execution/resume and isolated FA2 CUDA checks; five-request model smoke verified; repeated PCM equal and zero-call replay.

- [2026-11-09 prompt coherence](2026-11-09-prompt-coherence.md): recorded TASK-038
  48-attempt prompt labels, deviations, role/timbre scores, replay and limitations.

- [Expanded release](2026-11-09-expanded-release.md): TASK-034 expansion execution, local package and verification.
