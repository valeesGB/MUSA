# RM-001: MUSA multimodal music-library retrieval

| Field | Value |
| --- | --- |
| ID | RM-001 |
| Status | draft |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| Supersedes | none |
| Replaced by | none |

## Goal and completion criteria

Build an English-only Python retrieval engine and CLI that accepts semantic text
plus explicit musical constraints and returns ranked, traceable audio loops.

Start with the verified 400-loop FSLD proxy, then evaluate on the 9,486-loop full
library. Completion means reproducible indexing, working hybrid retrieval, and
an automatic evaluation report—not a predetermined improvement over baselines.

## Scope and confirmed requirements

Confirmed by the user during roadmap drafting:

- Deliver a reusable retrieval engine and CLI accepting text and explicit constraints.
- Queries are English only; no translation layer.
- Build incrementally toward a reproducible thesis evaluation.
- Offline GPU access is available elsewhere; jobs must be resumable and artifacts portable.
- Use automatic evaluation only. Perceived stylistic relevance remains unvalidated.

LLM query interpretation, reference-audio queries, composition, and REAPER
integration remain outside this task. The indexed library combines audio and
text even though v1 queries use text and constraints only.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Audit the library and freeze contracts | Check annotation coverage, inferred roles, key formatting, duplicate audio, and proxy/full ID consistency. Resolve discrepancies between annotation consolidation and its documentation. Preserve source IDs and label provenance. | A reproducible audit distinguishes verified annotations, inferred labels, missing values, and eligible evaluation subsets; initial query/result contracts are defined. | [TASK-001](../tasks/TASK-001-catalog-audit.md); query/result contract task to be created when actionable. |
| 2 | Extract acoustic descriptors | Implement cached extraction of estimated BPM, chroma summary, LFER, spectral centroid, and mean RMS. Document preprocessing, units, parameters, and failure handling. Preserve original audio. | Every proxy loop has features or a recorded extraction failure; rerunning reuses valid cached outputs. | Milestone 1 |
| 3 | Establish dense retrieval | Smoke-test the proposed LAION-CLAP encoder on the external GPU, freeze the checkpoint and preprocessing in a manifest, then extract proxy embeddings. Implement normalized cosine search using an exact in-memory matrix. | An English text query returns reproducible ranked loops with valid file paths and scores. | Milestone 1; features are not required for the dense baseline. |
| 4 | Implement hybrid retrieval | Add catalog filters, acoustic thresholds, BM25 over existing text tags, and reciprocal rank fusion of dense and lexical results. | Structured queries work end to end through Python and CLI interfaces; requested hard constraints are never silently relaxed. | Milestones 2 and 3 |
| 5 | Evaluate and scale | Run automatic comparisons on the proxy, freeze configuration, then extract and index the full library using the same pipeline. | Versioned reports contain constraint compliance, annotation-based relevance, result coverage, failures, and latency for both library sizes. | Milestone 4 |

## Interfaces and behavior — proposed defaults

These are roadmap proposals, not implemented behavior or experimentally validated choices.

- Define a validated query containing English `text`, optional role, BPM
  target/tolerance, exact key, acoustic bounds, and `top_k` (default 5).
- Return sample ID, relative audio path, rank, component scores, fused score,
  relevant descriptors, and constraint diagnostics. Support JSON output for
  later integration.
- Use annotated BPM when present, otherwise estimated BPM, and expose its
  provenance. Default tolerance is ±4%; half/double-tempo matching requires an
  explicit option.
- Treat key constraints as exact matches initially. Exclude candidates with
  missing values for requested hard constraints; return fewer results or an
  empty result with diagnostics when necessary.
- Store features, embeddings, ordered sample IDs, and extraction manifests
  separately from source catalogs. Cache by audio hash and extraction configuration.
- Transfer manifests and derived artifacts from the external GPU machine;
  retrieval runs locally without requiring that GPU.
- Use deterministic tie-breaking and equal-weight RRF with constant 60. Rank all
  eligible candidates initially, avoiding approximate search and candidate truncation.

## Validation strategy

- Implement the documented A–D configurations and add D without BM25 to isolate
  the lexical branch's contribution.
- Freeze benchmark queries before final evaluation, with separate development
  and evaluation sets. Include role-only, semantic, BPM, key, acoustic, combined,
  and impossible requests.
- Report role precision, constraint compliance, returned-result coverage, and
  empty-result rate. Separate independent annotation-based checks from checks
  that merely confirm filters behave correctly.
- Omit stylistic NDCG and semantic Recall@k without independent relevance
  judgments. Automatic role labels do not validate perceived musical style.
- Measure query encoding and retrieval latency separately, including cold/warm
  runs and median/p95. Treat existing performance targets as hypotheses.
- Test synthetic audio feature behavior, missing annotations, corrupt files,
  embedding alignment, cache invalidation, deterministic ranking, and strict filtering.

## Assumptions and open questions

- Current starting point: verified proxy/full audio and catalogs; ingestion code
  exists, but feature extraction, embeddings, indexing, and retrieval remain to build.
- TODO: exact CLAP checkpoint, GPU environment, preprocessing, descriptor
  parameters, acoustic thresholds, and benchmark size. Resolve through documented
  smoke tests and development experiments before final evaluation.
- Broad role mappings and missing musical annotations require audit before
  treating catalog fields as evaluation ground truth.
- Older experiment notes contain illustrative predictions and broader evaluation
  proposals. This roadmap's confirmed automatic-only scope excludes unsupported
  claims of stylistic quality; it does not establish any experimental results.

## Related memory

- [Context](../context.md) and [decision log](../decisions.md).
- [Dataset specification](../datasets/fsld.md).
- [Download and verification notes](../experiments/2026-11-05-fsld-download.md).
- [Retrieval metrics](../evaluation/retrieval-metrics.md) and
  [ablation protocol](../evaluation/ablation-study.md).
- [Retrieval sources](../literature/index.md) and [proposed design](../design/multimodal-retrieval.md).

## Progress and next action

- Planning record saved; retrieval implementation has not begun under this roadmap.
- First implementation deliverable: catalog audit and query/result contracts,
  before feature extraction.
- Next task: [TASK-001: Audit FSLD catalogs and annotation provenance](../tasks/TASK-001-catalog-audit.md).
- No dataset download blockers reported. Model, extraction, and evaluation
  choices remain open as listed above.
- After each milestone, update project status and decisions; record extraction
  settings and benchmark commands in experiment notes.

## Change history

- 2026-11-05: Saved the complete retrieval roadmap as a draft, separating
  user-confirmed scope from proposed implementation defaults.
- 2026-11-05: Refreshed links for the knowledge-base migration; draft status,
  milestone scope and next audit task are unchanged.
