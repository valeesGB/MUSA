# TASK-014: Build web interface for human listening judgments

| Field | Value |
| --- | --- |
| ID | TASK-014 |
| Parent roadmap | none |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| GitHub issue | [#26](https://github.com/valeesGB/MUSA/issues/26) |
| GitHub PR | [#27](https://github.com/valeesGB/MUSA/pull/27) |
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

- [x] Dedicated query set: 20–30 curated queries spanning varied tempos, keys, instrument roles, and descriptive prompts are specified and validated (`benchmarks/v1/listening_queries.json`).
- [x] Double-blind presentation: system identities (A, B, D) are completely masked; system audio order is independently randomized per trial.
- [x] Interactive audio playback: Web UI supports instant play/pause, seamless looping, volume control, and solo auditioning of candidate loops.
- [x] Multi-dimensional scoring: captures 1–5 Likert scales for (1) Semantic Prompt Fit, (2) Musical Constraint Fit, (3) Production Usability, and an overall forced-choice preference.
- [x] FastAPI streaming: server streams local WAV files efficiently via HTTP 206 partial content range requests.
- [x] Reproducible export & analysis: session logs are validated and analyzed by a script producing publication-ready MOS tables and preference win shares (`scripts/analyze_listening_results.py`).

## Verification evidence

- **Test suite**: 181 unit and integration tests pass cleanly (`pytest tests -q`).
- **Curated query suite & trial pre-computation**:
  - `benchmarks/v1/listening_queries.json`: 25 curated queries across 5 categories (`organic-acoustic`, `electronic-dance`, `harmonic-melodic`, `bass-rhythm`, `ambient-cinematic`).
  - `scripts/prepare_listening_trials.py`: pre-computed top-1 candidates for Configurations A (unconstrained text-only), B (metadata-only baseline, ID-sorted), and D (full multimodal hybrid with hard filters and RRF fusion), outputting verified trials to `benchmarks/v1/listening_trials.json`.
- **FastAPI backend & Double-blind protocol** (`src/musa/evaluation/web/server.py`):
  - Verified random double-blind candidate mapping (`c1`, `c2`, `c3`), ensuring zero leakage of configuration letters, scores, or sample IDs to the client.
  - Verified atomic session logging to `output/listening_sessions/<session_id>.json` with secure unblinding.
  - Verified HTTP 206 partial content range requests for audio scrubbing and path traversal protections.
- **Frontend client** (`src/musa/evaluation/web/static/`):
  - Fully responsive, studio-themed UI (`index.html`, `style.css`, `app.js`) with custom transport controls (Play/Pause, Solo, Loop, Scrubbing, Volume) and 1–5 Likert rating forms.
- **Analysis tooling** (`scripts/analyze_listening_results.py`):
  - Verified aggregation of completed sessions, computing Mean Opinion Scores (MOS), standard deviations, and preference win rates.
- **Automated verification** (`tests/test_listening_server.py`):
  - 6 dedicated tests verifying health check, double-blind masking, audio streaming range responses, path traversal rejection, session submission/unblinding, schema validation, and analysis reporting.

## Blockers and next action

- Blockers: none.
- Next action: submit PR linking issue #26 and await reviewer sign-off.

## Related files and memory

- [Evaluation index](../evaluation/index.md), [design index](../design/index.md).
- [RM-001 roadmap](../roadmaps/RM-001-multimodal-retrieval.md), [TASK-011](../tasks/TASK-011-proxy-evaluation.md), [TASK-012](../tasks/TASK-012-full-library-evaluation.md).

## Change history

- 2026-11-06: Implemented FastAPI server, static frontend, listening trial pre-computation, analysis script, automated tests, and verified all acceptance criteria.
- 2026-11-06: Created task record and opened GitHub issue #26.
