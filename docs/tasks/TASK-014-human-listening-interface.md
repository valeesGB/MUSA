# TASK-014: Build web interface for human listening judgments

| Field | Value |
| --- | --- |
| ID | TASK-014 |
| Parent roadmap | none |
| Status | todo |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| GitHub issue | [#26](https://github.com/valeesGB/MUSA/issues/26) |
| GitHub labels | `area:evaluation`, `documentation` |
| Dependencies | [TASK-009](TASK-009-engine-cli.md), [TASK-011](TASK-011-proxy-evaluation.md), [TASK-012](TASK-012-full-library-evaluation.md) |

## Objective

Implement a FastAPI-based listening test interface and protocol to collect double-blind human judgments on loop retrieval outcomes (comparing Configurations A, B, and D), directly resolving the unvalidated perceptual quality gap identified in RM-001.

## Prerequisites and constraints

Prerequisites include verified retrieval engine CLI (TASK-009), frozen benchmark v1 protocol (TASK-010), and verified proxy/full indexed artifacts (TASK-011, TASK-012).
Local execution only on localhost; no external participant tracking cookies or cloud databases.
Private participant identifying information must not be committed to Git.
English-only text queries. Real-time DAW control remains deferred.

## Implementation steps

1. Create a curated 20–30 query listening suite in `benchmarks/v1/listening_queries.json` spanning diverse genres, timbral descriptions, and musical constraints.
2. Build FastAPI server streaming local WAV audio with HTTP range requests and serving blinded evaluation sessions.
3. Build audio-centric web frontend supporting seamless looping, solo auditioning, side-by-side comparison, and 1–5 Likert rating forms.
4. Implement evaluation session exporter saving structured, anonymized responses and unblinding keys to versioned JSON/CSV files.
5. Create repeatable analysis script (`scripts/analyze_listening_results.py`) computing Mean Opinion Scores (MOS), preference win-rates, and statistical significance tests.

## Deliverables

- Curated 20–30 query listening suite (`benchmarks/v1/listening_queries.json`).
- FastAPI backend serving blinded trials, streaming audio with byte-range requests, and logging evaluation sessions.
- Audio-centric web frontend supporting seamless looping, solo auditioning, side-by-side comparison, and 1–5 Likert rating forms.
- Evaluation session exporter saving structured, anonymized responses and unblinding keys to versioned JSON/CSV files.
- Repeatable analysis script (`scripts/analyze_listening_results.py`) computing Mean Opinion Scores (MOS), preference win-rates, and statistical significance tests.

## Acceptance criteria

- [ ] Dedicated query set: 20–30 curated queries spanning varied tempos, keys, instrument roles, and descriptive prompts are specified and validated.
- [ ] Double-blind presentation: system identities (A, B, D) are completely masked; system audio order is independently randomized per trial.
- [ ] Interactive audio playback: Web UI supports instant play/pause, seamless looping, volume control, and solo auditioning of candidate loops.
- [ ] Multi-dimensional scoring: captures 1–5 Likert scales for (1) Semantic Prompt Fit, (2) Musical Constraint Fit, (3) Production Usability, and an overall forced-choice preference.
- [ ] FastAPI streaming: server streams local WAV files efficiently via HTTP 206 partial content.
- [ ] Reproducible export & analysis: session logs are validated and analyzed by a script producing publication-ready MOS tables and significance figures.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes, and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: none.
- Next action: create dedicated issue branch `issue-26-listening-interface`, implement curated listening query suite, and build FastAPI server.

## Related files and memory

- [Evaluation index](../evaluation/index.md), [design index](../design/index.md).
- [RM-001 roadmap](../roadmaps/RM-001-multimodal-retrieval.md), [TASK-011](../tasks/TASK-011-proxy-evaluation.md), [TASK-012](../tasks/TASK-012-full-library-evaluation.md).

## Change history

- 2026-11-06: Created task record and opened GitHub issue #26.
