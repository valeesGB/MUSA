# RM-001: MUSA multimodal music-library retrieval

| Field | Value |
| --- | --- |
| ID | RM-001 |
| Status | completed |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub tracker | [#1](https://github.com/valeesGB/MUSA/issues/1) |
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
- TASK-005 uses this workstation’s two RTX A6000 GPUs, replacing the unspecified
  external environment; jobs must be resumable and artifacts portable.
- Use automatic evaluation only. Perceived stylistic relevance remains unvalidated.

LLM query interpretation, reference-audio queries, composition, and REAPER
integration remain outside this task. The indexed library combines audio and
text even though v1 queries use text and constraints only.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Audit the library and freeze contracts | Check annotation coverage, inferred roles, key formatting, duplicate audio, and proxy/full ID consistency. Resolve discrepancies between annotation consolidation and its documentation. Preserve source IDs and label provenance. | A reproducible audit distinguishes verified annotations, inferred labels, missing values, and eligible evaluation subsets; initial query/result contracts are defined. | [TASK-001](../tasks/TASK-001-catalog-audit.md); [TASK-003](../tasks/TASK-003-retrieval-contracts.md). |
| 2 | Extract acoustic descriptors | Implement cached extraction of estimated BPM, chroma summary, LFER, spectral centroid, and mean RMS. Document preprocessing, units, parameters, and failure handling. Preserve original audio. | Every proxy loop has features or a recorded extraction failure; rerunning reuses valid cached outputs. | [TASK-004](../tasks/TASK-004-acoustic-descriptors.md) after [TASK-003](../tasks/TASK-003-retrieval-contracts.md) |
| 3 | Establish dense retrieval | Smoke-test the proposed LAION-CLAP encoder on the external GPU, freeze the checkpoint and preprocessing in a manifest, then extract proxy embeddings. Implement normalized cosine search using an exact in-memory matrix. | An English text query returns reproducible ranked loops with valid file paths and scores. | [TASK-005](../tasks/TASK-005-clap-validation.md) → [TASK-006](../tasks/TASK-006-dense-retrieval.md); after contracts, independent of descriptors. |
| 4 | Implement hybrid retrieval | Add catalog filters, acoustic thresholds, BM25 over existing text tags, and reciprocal rank fusion of dense and lexical results. | Structured queries work end to end through Python and CLI interfaces; requested hard constraints are never silently relaxed. | [TASK-007](../tasks/TASK-007-strict-filters.md); [TASK-008](../tasks/TASK-008-bm25-fusion.md); [TASK-009](../tasks/TASK-009-engine-cli.md) |
| 5 | Evaluate and scale | Run automatic comparisons on the proxy, freeze configuration, then extract and index the full library using the same pipeline. | Versioned reports contain constraint compliance, annotation-based relevance, result coverage, failures, and latency for both library sizes. | [TASK-010](../tasks/TASK-010-benchmark-protocol.md); [TASK-011](../tasks/TASK-011-proxy-evaluation.md); [TASK-012](../tasks/TASK-012-full-library-evaluation.md); [TASK-013](../tasks/TASK-013-retrieval-report.md) |

## Task and issue decomposition

TASK-001 audit is complete with [acceptance evidence](../experiments/2026-11-05-fsld-catalog-audit.md#acceptance-and-verification-evidence); TASK-003 contracts are also complete with [evidence](../experiments/2026-11-05-retrieval-contracts.md); TASK-004 descriptors are complete with [evidence](../experiments/2026-11-05-acoustic-descriptors.md); TASK-005 is complete with [GPU validation evidence](../experiments/2026-11-05-clap-gpu-validation.md); eight remaining implementation tasks are `todo`. Issue creation alone
supplies no implementation acceptance evidence. Supporting task records are published with the audit in
[PR #14](https://github.com/valeesGB/MUSA/pull/14), merged on 2026-11-05.

| Task | Issue | Depends on |
| --- | --- | --- |
| [TASK-001](../tasks/TASK-001-catalog-audit.md): Audit FSLD catalogs and annotation provenance | [#2](https://github.com/valeesGB/MUSA/issues/2) | none |
| [TASK-003](../tasks/TASK-003-retrieval-contracts.md): Define retrieval query, result, and artifact contracts | [#3](https://github.com/valeesGB/MUSA/issues/3) | [TASK-001](../tasks/TASK-001-catalog-audit.md) |
| [TASK-004](../tasks/TASK-004-acoustic-descriptors.md): Implement cached acoustic descriptor extraction | [#4](https://github.com/valeesGB/MUSA/issues/4) | [TASK-003](../tasks/TASK-003-retrieval-contracts.md) |
| [TASK-005](../tasks/TASK-005-clap-validation.md): Validate CLAP on the external GPU and freeze encoder settings | [#5](https://github.com/valeesGB/MUSA/issues/5) | [TASK-003](../tasks/TASK-003-retrieval-contracts.md) |
| [TASK-006](../tasks/TASK-006-dense-retrieval.md): Build resumable embedding extraction and exact dense retrieval | [#6](https://github.com/valeesGB/MUSA/issues/6) | [TASK-005](../tasks/TASK-005-clap-validation.md) |
| [TASK-007](../tasks/TASK-007-strict-filters.md): Implement strict catalog and acoustic filters | [#7](https://github.com/valeesGB/MUSA/issues/7) | [TASK-004](../tasks/TASK-004-acoustic-descriptors.md) |
| [TASK-008](../tasks/TASK-008-bm25-fusion.md): Implement BM25 indexing and reciprocal rank fusion | [#8](https://github.com/valeesGB/MUSA/issues/8) | [TASK-006](../tasks/TASK-006-dense-retrieval.md), [TASK-007](../tasks/TASK-007-strict-filters.md) |
| [TASK-009](../tasks/TASK-009-engine-cli.md): Expose retrieval through a reusable engine and CLI | [#9](https://github.com/valeesGB/MUSA/issues/9) | [TASK-008](../tasks/TASK-008-bm25-fusion.md) |
| [TASK-010](../tasks/TASK-010-benchmark-protocol.md): Freeze the automatic benchmark and ablation protocol | [#10](https://github.com/valeesGB/MUSA/issues/10) | [TASK-003](../tasks/TASK-003-retrieval-contracts.md) |
| [TASK-011](../tasks/TASK-011-proxy-evaluation.md): Run and document proxy evaluation | [#11](https://github.com/valeesGB/MUSA/issues/11) | [TASK-009](../tasks/TASK-009-engine-cli.md), [TASK-010](../tasks/TASK-010-benchmark-protocol.md) |
| [TASK-012](../tasks/TASK-012-full-library-evaluation.md): Extract, index, and evaluate the full FSLD library | [#12](https://github.com/valeesGB/MUSA/issues/12) | [TASK-011](../tasks/TASK-011-proxy-evaluation.md) |
| [TASK-013](../tasks/TASK-013-retrieval-report.md): Publish reproducibility instructions and final retrieval report | [#13](https://github.com/valeesGB/MUSA/issues/13) | [TASK-012](../tasks/TASK-012-full-library-evaluation.md) |

TASK-010 can proceed alongside extraction/retrieval after TASK-003. Descriptor
extraction (TASK-004) and CLAP validation (TASK-005) can proceed independently
after contracts. Adoption of checkpoint, extraction and ranking defaults requires
documented rationale and evidence in the responsible task; this decomposition
does not adopt RM-001 for execution.

## GitHub labels and milestones

Organized on 2026-11-05 at the user's request. All thirteen issues use
`roadmap:rm-001`; the tracker also uses `epic`. Task area labels are
`area:data`, `area:contracts`, `area:audio-features`, `area:embeddings`,
`area:retrieval`, `area:cli` and `area:evaluation`; the final report also uses
`documentation`. Labels describe scope, not implementation status or priority.

| GitHub milestone | Task issues |
| --- | --- |
| [RM-001 M1: Audit and contracts](https://github.com/valeesGB/MUSA/milestone/1) | [#2](https://github.com/valeesGB/MUSA/issues/2), [#3](https://github.com/valeesGB/MUSA/issues/3) |
| [RM-001 M2: Acoustic descriptors](https://github.com/valeesGB/MUSA/milestone/2) | [#4](https://github.com/valeesGB/MUSA/issues/4) |
| [RM-001 M3: Dense retrieval](https://github.com/valeesGB/MUSA/milestone/3) | [#5](https://github.com/valeesGB/MUSA/issues/5), [#6](https://github.com/valeesGB/MUSA/issues/6) |
| [RM-001 M4: Hybrid engine and CLI](https://github.com/valeesGB/MUSA/milestone/4) | [#7](https://github.com/valeesGB/MUSA/issues/7), [#8](https://github.com/valeesGB/MUSA/issues/8), [#9](https://github.com/valeesGB/MUSA/issues/9) |
| [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) | [#10](https://github.com/valeesGB/MUSA/issues/10), [#11](https://github.com/valeesGB/MUSA/issues/11), [#12](https://github.com/valeesGB/MUSA/issues/12), [#13](https://github.com/valeesGB/MUSA/issues/13) |

No due dates or assignees were added. The tracker spans all five milestones and
has no single milestone. TASK-010 belongs to milestone 5 by deliverable, but can
start after contracts alongside extraction, as its dependencies specify.

Verification: GitHub API readback confirmed labels on all thirteen issues,
milestone assignments on all twelve task issues, no milestone due dates, and
unchanged task bodies, issue states and assignees. RM-001 remains draft and all
implementation acceptance criteria remain unchecked. Earlier decomposition
verification below records the state before this metadata update.

## Interfaces and behavior — contract defaults and remaining proposals

Query/result/artifact defaults are adopted in [contracts v1](../design/retrieval-contracts-v1.md). Ranking algorithms remain proposals, and no retrieval performance is established.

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
- CLAP checkpoint, GPU environment and preprocessing are fixed by
  [TASK-005](../tasks/TASK-005-clap-validation.md); CPU descriptors are fixed by
  TASK-004. TODO: acoustic thresholds and benchmark size. Resolve through
  documented development experiments before final evaluation.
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

- Active execution authorized for TASK-001 and TASK-003; model/extraction/ranking proposals
  remain provisional. Audit implementation and measured provenance/eligibility are
  recorded in the [experiment](../experiments/2026-11-05-fsld-catalog-audit.md).
- M1 audit is complete: 35 tests pass, two local runs exit `0`, and all 14
  comparable report artifacts match. TASK-003 contracts are verified (92 tests
  and both local audited catalogs); M1 exit criteria are met.
- M2 is complete: [PR #16](https://github.com/valeesGB/MUSA/pull/16) is open for review;
  two validated 400-row proxy passes, zero field failures, complete
  cache reuse and preserved sources; see [evidence](../experiments/2026-11-05-acoustic-descriptors.md).
- TASK-005 is complete: both RTX A6000 GPUs pass allocation/computation, two
  GPU runs agree exactly, CPU/GPU text differences are at most `1.30385160446167e-07`,
  and all 127 tests pass. [Evidence](../experiments/2026-11-05-clap-gpu-validation.md).
  [PR #17](https://github.com/valeesGB/MUSA/pull/17) is open for review, unmerged.
  [Encoder settings](../design/clap-candidate-v1.md) are adopted; M3 remains open
  until TASK-006 delivers dense retrieval.
- TASK-006 is complete: [proxy evidence](../experiments/2026-11-05-dense-retrieval.md)
  records all 400 embeddings, zero failures, safe resume/cache reuse, copied CPU
  compatibility and exact deterministic retrieval. M3 exit criteria are met.
  [PR #20](https://github.com/valeesGB/MUSA/pull/20) is open for review, unmerged.
- Next tasks: hybrid integration TASK-008 and benchmark protocol TASK-010.
- No dataset download blockers reported. Model, extraction, and evaluation
  choices remain open as listed above.
- After each milestone, update project status and decisions; record extraction
  settings and benchmark commands in experiment notes.

## Decomposition verification — 2026-11-05

Read back all 13 issues using `gh issue list --repo valeesGB/MUSA --state all
--limit 100 --json number,title,body,url,state,assignees,labels,milestone`.
Verified twelve unique task IDs, reciprocal task/roadmap/issue links, dependency
order and consistency, coverage of all five milestones, and verbatim acceptance
checklist agreement between task records and issue bodies. At that readback all issues were open,
unassigned, without labels or milestones. Local Markdown targets resolve;
`git diff --check` passes. TASK-002 is unchanged. These checks verify planning
consistency only; no retrieval implementation or research claim was validated.
No LaTeX changed, so `make thesis` was not required.

## Change history

- 2026-11-05: Saved the complete retrieval roadmap as a draft, separating
  user-confirmed scope from proposed implementation defaults.
- 2026-11-05: Refreshed links for the knowledge-base migration; draft status,
  milestone scope and next audit task are unchanged.
- 2026-11-05: Decomposed into twelve linked GitHub issues and task records,
  preserving TASK-001 and completed TASK-002; draft status and technical proposals remain unchanged.
- 2026-11-05: Added scoped labels and five GitHub milestones at user request;
  synchronized task metadata and verified persisted assignments.

- 2026-11-05: Began authorized TASK-001 execution; activated roadmap, retaining
  later tasks and technical choices as pending/provisional. Audit evidence linked above.

- 2026-11-05: Completed TASK-001; contracts TASK-003 is next and M1 remains open.

- 2026-11-05: Completed TASK-003 contract acceptance; M1 exit criteria met. See contract verification evidence; PR review state is recorded in TASK-003.

- 2026-11-05: Completed TASK-005 GPU/CPU acceptance and adopted encoder settings;
  TASK-006 is next and M3 remains open.

- 2026-11-05: TASK-008 acceptance complete: [158 tests and real proxy traces](../experiments/2026-11-05-bm25-fusion.md);
  [PR #21](https://github.com/valeesGB/MUSA/pull/21) open/unmerged. TASK-009 next.
- 2026-11-05: TASK-009 meets M4 interface/strictness criteria with [recorded verification](../experiments/2026-11-05-engine-cli.md);
  [PR #22](https://github.com/valeesGB/MUSA/pull/22) open/unmerged.
- 2026-11-05: TASK-011 acceptance complete: [all five proxy ablations and exact timing protocol](../experiments/2026-11-05-proxy-evaluation.md),
  175 tests and no failures; [PR #23](https://github.com/valeesGB/MUSA/pull/23) open/unmerged.
- 2026-11-05: TASK-012 full library evaluation complete: [9,486-loop evaluation](../experiments/2026-11-05-full-library-evaluation.md),
  175 tests pass; [PR #24](https://github.com/valeesGB/MUSA/pull/24) open/unmerged.
- 2026-11-05: TASK-013 reproducibility instructions and roadmap assessment complete: [workflow and report](../design/retrieval-reproduction-v1.md);
  [PR #25](https://github.com/valeesGB/MUSA/pull/25) open/unmerged. All M1–M5 criteria met.

## Issue execution plan — 2026-11-05

User authorized all open issues, one agent per issue. Live inspection
found issues #1 and #6–#13 open; PRs #14–#17 are merged. Main baseline: `259e46c`.

| Wave | Issue / owner | Planned implementation and verification |
| --- | --- | --- |
| 1 | #6 / dense agent | Resumable hash/config-keyed frozen CLAP extraction, portable aligned manifests, exact cosine ranking; interruption/staleness/tie tests and real 400-loop GPU extraction plus CPU query/transfer checks. (Delivered in PR #20) |
| 1 | #7 / filters agent | Contract-based role, annotated-first tempo, exact key and inclusive acoustic bounds; test missing values, boundaries, impossible requests, diagnostics and explicit half/double tempo. (Delivered in PR #18) |
| 1 | #10 / benchmark agent | Freeze versioned English development/evaluation queries, executable A–D and no-BM25 definitions, metric denominators and cold/warm latency protocol; validate schemas and category coverage before evaluation. (Delivered in PR #19) |
| 2 | #8 / fusion agent | Integrate verified #6/#7, document BM25 fields/tokenization and equal-weight RRF; test complete eligible rankings, ties, empty lexical matches and reproducibility. (Delivered in PR #21) |
| 3 | #9 / engine agent | Reusable engine and structured JSON CLI, actionable errors and proxy examples; verify Python/CLI equivalence and contract-valid results. (Delivered in PR #22) |
| 4 | #11 / proxy agent | Integrate #9/#10, run frozen five-configuration proxy evaluation, preserve machine-readable reports, environment, failures and separate latencies; freeze scaling configuration. (Delivered in PR #23) |
| 5 | #12 / full agent | Run same portable/resumable pipeline and benchmark on all 9,486 samples; validate completeness/alignment/hashes and document deviations and comparability. (Delivered in PR #24) |
| 6 | #13 / report agent | Verify reproducibility commands, link both reports and frozen versions, assess each completion criterion with evidence and explicit limits. (Delivered in PR #25) |
| 7 | #1 / tracker agent | Reconcile roadmap, registries and current status with all verified deliverables and PR states; assess tracker acceptance and open final linked PR. |

Every issue delivered verified commits, a pushed branch and a PR against `main`
with `Closes #N`, behavior, verification and limitations. Issues remain open pending merge.
