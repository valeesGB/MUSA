# Current status

## RM-003 GitHub alignment — 2026-11-09

Tracker #56, task issues #58–65/#69–70 and milestones 11–16 now follow the
current generated-sample roadmap. #69 is default M1, #70 is labeling/validation;
#57 has no active milestone and #63 is closed as not planned. Active descriptions
replace superseded planning. Execution issues remain open; no work is marked
complete by this synchronization. Current documentation is published on branch
`docs/rm-003-retrieval-alignment`; prior experiments remain unchanged.

## RM-003 focuses on generated samples — 2026-11-09

[RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) now delivers generation,
labeling and validation of artificial audio samples. Former M1b/TASK-036 is the
default unchecked M1; TASK-027 remains completed history and is removed from active
prerequisites. Current M1–M6 cover interface readiness, protocol/contracts,
generation/labeling pipeline, generation/audit, labeling/validation and dataset release.

TASK-037 now owns independent audio labeling, classifier/sample validation and
final field-level label decisions; TASK-034 releases the labeled collection and
evidence. TASK-033 is cancelled in this scope. Retrieval comparisons, CLAP/index
extraction, engine/CLI migration and query evaluation are not release prerequisites.
Compatible contract fields, explicit unknowns and later validation against generated
sounds remain intact; no other-benchmark classifier validation is planned.

Next: TASK-036 software/interface checks, then TASK-028/029 generation/labeling
protocol and dataset contracts. Generator/annotation resources and numeric settings
remain unresolved. All active tasks stay todo; no current milestone is completed.
This is local planning only, with no generation, inference, collection, production
code/schema change or GitHub synchronization. Earlier dated scope summaries below
are historical where superseded by this dataset focus.
Verification: 461 local Markdown targets resolve; task registries, active reciprocal
dependencies and acyclic IDs pass. M1–M6 are unchecked and dataset release has no
TASK-027/TASK-033 prerequisite. Compatible contract fields and source/test/benchmark
artifacts are unchanged; `git diff --check` passes. No application test or thesis
build was required for planning-only edits.

## Classifier validation deferred to generated sounds — 2026-11-09

The user removes validation on other benchmarks and keeps compatible contract
fields. Updated [classifier design](design/benchmark-classifiers-v2.md), roadmap
and task dependencies: TASK-036 checks interfaces/software only; TASK-028/029/031
prepare the pipeline; TASK-032 generates sounds; TASK-035 prepares annotations;
new [TASK-037](tasks/TASK-037-generated-classifier-validation.md) validates classifiers
on that generated audio later, before classifier-quality-dependent TASK-033 reporting.
Historical M6 listening preparation is scheduled before M4b validation in the
roadmap's execution order. All unstarted tasks stay todo.

No fresh FSLD/OpenMIC/IRMAS confirmation, reference-support audit or new trained-head
gate blocks generation. Four-role fields, nullable decisions, provenance, native
diagnostics and existing BPM/acoustic contracts remain intact. Experimental
predictions may be exported with null validation receipts; independent audio labels
are still needed for later accuracy claims. Prior evidence/API artifacts are preserved.

Next: implement TASK-036 compatible interfaces/software checks and freeze the
generation/later-validation plan in TASK-028. This is local planning only; no
generation, classifier inference, annotation collection or production code/schema
change occurred. GitHub remains unsynchronized. Earlier dated summaries below
are superseded where they require fresh external-reference validation.
Verification: 483 local links resolve; TASK-027–037 registry/title/status/dependency
parity, unique IDs and acyclic dependencies pass; design targets match current
Role/Query/Descriptors. `git diff --check` passes. Source, tests and benchmark
artifacts are unchanged; no application test or thesis build was needed.

## Benchmark-aligned classifier redesign — 2026-11-08

The user clarifies that RM-003 must redesign classifiers for current benchmark
schema/contracts, rather than retain them only as optional diagnostics. Added
[v2 architecture](design/benchmark-classifiers-v2.md) and todo
[TASK-036](tasks/TASK-036-benchmark-classifier-redesign.md): direct four-role learning,
typed prediction/provenance/abstention records, reused BPM/acoustic descriptors,
explicit unsupported key, and separate predicted metadata/evaluation labels.
M1b precedes TASK-028 freeze; TASK-031 integrates the validated producer/adapter.

Next: audit fresh role-reference support and freeze TASK-036's model/validation
protocol. Prior role-sum API/results remain unchanged; no model training, inference,
threshold adoption or production schema change occurred. The model architecture,
numeric gates and source-aware ingestion still need implementation/validation.
This is local planning; GitHub wording remains unsynchronized.
Verification: 441 local Markdown targets resolve, TASK-027–036 registry/title/
status/dependency parity and acyclic IDs pass; current Role/Query/Descriptors
definitions match the design targets. `git diff --check` passes. No application
tests or thesis build are needed for these planning-only edits.

## RM-003 retrieval-aligned redesign — 2026-11-08

[RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) and TASK-028–035 now plan
coverage of the implemented MUSA engine: English text, four musical roles,
BPM/key/acoustic constraints, combined/constraint-only queries and the five frozen
A/B/C/D/D-no-BM25 ablations. The former six-instrument quota and audio-only primary
assumptions are superseded; detailed execution settings remain proposed.

TASK-027 evidence and completed assessment remain intact; role sums are not adopted.
Next: TASK-028 freezes a capability/label-source plan or scoped stop; TASK-029
specifies source-aware ingestion because current contracts require FSLD identity,
proxy/full memberships and non-null roles. TASK-031 must implement and verify real
synthetic engine/CLI integration before a pilot. Independent role/key/text sources
and verified generator resources remain unresolved. TASK-028–035 stay todo.

Documentation only on `docs/rm-003-retrieval-alignment`, based on the existing
classifier branch. No new experiment, production change, commit/push or GitHub
issue/PR update; external issue/milestone wording still reflects the original plan.
Verification: 382 local Markdown targets resolve; task IDs/dependencies are unique
and acyclic; TASK-027–035 titles/dates/statuses match the registry; no unstarted
task is marked complete. `git diff --check` passes. No application tests or thesis
build were needed for documentation-only edits.
Prior sections below are dated evidence, not the current RM-003 next action.

## FSLD validation of summed role scores — 2026-11-08

[Predeclared FSLD assessment](experiments/2026-11-08-fsld-role-score-validation.md)
finds that the current raw-sum mapping **is not validated as a MUSA role classifier**.
339 eligible annotated loops, uploader/byte-separated development 163 and held-out
176, fixed mapping and development-only thresholds. Held-out P/R: bass 0.227/0.625,
drums 0.571/0.720, keys 0.251/0.977, lead 0.286/1.000. No role meets precision/AP
criteria, independently of native short-clip failures. Keys/lead rank poorly and
predict nearly everything; raw argmax accuracy is 22.7%.

Native inference error isolation is corrected: a sub-second clip previously
poisoned later predictions. Initial failed attempt and diagnostic are preserved;
model state now restarts before the next clip, without retries, padding or dropping.
Corrected coverage is 336/339, with three genuine sub-second failures. All 40
initially successful vectors reproduce exactly. [Metrics and uncertainty](../benchmarks/classifier-role-validation-v1/metrics.md)
retain every reference/failure and uploader-cluster intervals. Vocal lacks positive
support; fx/other remain unsupported.

243 tests pass (two existing warnings), deterministic replay, source/model and
prior-artifact checks, split/annotation integrity and Markdown/diff checks pass.
Delivery: [PR #68](https://github.com/valeesGB/MUSA/pull/68), open and unmerged;
issue #57 open. The raw-sum adapter remains numerically correct and experimental;
no current role threshold, catalog label or retrieval default is adopted/changed.
Next: separate role-aware modeling with untouched groups/labels, and explicit
short-clip preprocessing validation. Prior instrument-presence findings remain;
no generated audio or full generation/retrieval pilot was run.

## Classifier output alignment — 2026-11-08

User-requested [raw subclass sums](design/classifier-role-score-sums.md) are
implemented as a separate configurable Essentia adapter. Default family proxies
produce bass/drums/keys/lead/vocal scores; fx/other remain null, and five ambiguous
native labels remain explicitly unmapped. Sums can exceed one and are not calibrated
probabilities, validated FSLD roles or automatic decisions. Retrieval labels,
rankings, native inference and all v1/v2/v3 evidence remain unchanged.

[Verification](experiments/2026-11-08-classifier-role-score-sums.md): 236 tests pass
(two existing warnings), all 480 native records preserved with exact role-sum
replay, packaged JSON resource imports from the built wheel, prior artifact hashes
and Markdown/diff checks pass. The augmented export is under ignored data/; the
mapping/receipt are versioned. Delivery continues in
[PR #68](https://github.com/valeesGB/MUSA/pull/68), open and unmerged; issue #57 open.
Follow-up verification: all 480 exports match independent NumPy sums exactly;
three real audio clips reproduce native scores and role sums exactly. A reusable
CLI/live verifier and package-install step for `.venv-screening` are documented;
no aggregation logic fix or locked dependency change was needed.
Next: separately validate proposed role scores before fitting/adopting role
thresholds. No generation, relabeling, retrieval evaluation or full pilot was run.

## TASK-027 precision confirmation v3 — 2026-11-08

[Fresh reference confirmation](experiments/2026-11-08-classifier-precision-confirmation.md)
passes the predeclared reference gate for **Essentia piano, Essentia guitar and
PANNs piano**. V1/v2 artifacts are unchanged. 480 new ten-second OpenMIC clips
exclude all 502 previous artists; each target has 120 explicit positives and
120 negatives. Both models complete all 480 clips without failures (960 vectors).
Protocol, references and development-only thresholds were committed before inference.

[Per-class report](../benchmarks/classifier-feasibility-v3/metrics.md): P/R are
0.951/0.967, 0.939/0.775 and 0.921/0.975 respectively. Adjusted reference-precision
lower bounds are 0.880, 0.844 and 0.845 at standardized 50/50 prevalence, not
unknown deployment prevalence. All three thresholds equal their v2 F1 values;
there is no demonstrated operating-point improvement from changing the objective.
PANNs guitar abstains at development under the fixed constraints; its F1 comparator
is descriptive only. Preserve this negative result.

[Strings audit](datasets/strings-reference-access.md) verifies actual section
metadata: eight official MedleyDB recording/artist groups, none in the acquired
public sample; full audio needs owner access and support remains insufficient.
No solo-instrument substitution or strings inference. Bass/drums/synthesizer retain
v2 findings; full six-target adoption remains unvalidated.

219 tests pass (two existing warnings), deterministic replay, model/prior-artifact
hashes, changed Markdown targets and diff checks pass. Delivery:
[PR #68](https://github.com/valeesGB/MUSA/pull/68), open and unmerged; issue #57 open.
[Bounded generated-domain diagnostic plan](evaluation/generated-presence-followup.md)
is prepared, but a generator/checkpoint and independent listeners/annotations are
not available in project records; user input on these resources is pending.
No generated audio, participant collection, full pilot or retrieval run occurred.
TASK-028–035 remain todo; reference eligibility alone enables no production freeze.

## TASK-027 classifier presence reassessment — 2026-11-08

Continued [issue #57](https://github.com/valeesGB/MUSA/issues/57) in existing
[PR #68](https://github.com/valeesGB/MUSA/pull/68), open and unmerged on
`issue-57-classifier-feasibility`. [V2 evidence](experiments/2026-11-08-classifier-presence-feasibility.md)
reassesses v1 as **not yet validated**, not general classifier incapability;
IRMAS could not meet the original full six-target coverage rule regardless of scores.
Original v1 artifacts are byte-for-byte unchanged; inspected held-out data is exploratory.

Audit checks find no discrepancy in nine original clips per model: exact replay,
PANNs label/eval/direct-forward/decode consistency, Essentia metadata/patch shapes,
explicit defaults and aggregation. Shared upstream implementations are not independent
golden-output tests; native Essentia warnings remain disclosed. Bounded crop/padding
probes and expanded v1 thresholds are saved separately; no causal domain-shift verdict.

Predeclared v2 uses 252 development/250 held-out ten-second OpenMIC clips from
502 distinct artists, with explicit positive/negative/unknown semantics. Each of
five covered targets has >=30 positives and >=30 negatives per split; strings
sections remain uncovered. Thresholds were committed before held-out inference.
Both models complete 502/502 predictions without failures. Piano/guitar held-out
AP is 0.951–0.987, but no covered class meets the full conservative acceptance
gate; strings has insufficient evidence. [Class-specific metrics and uncertainty](../benchmarks/classifier-feasibility-v2/metrics.md)
retain all negative findings. No generated-domain screening target is adopted.

204 tests pass (two existing warnings), deterministic replay, model/v1 preservation
checks, changed Markdown targets and diff checks pass. No generated audio, full
pilot, retrieval experiment or manuscript change. Both held-out sets are now
inspected; future confirmation requires untouched references. Next: independently
adjudicated target-domain presence and strings-section coverage, or a scoped stop;
TASK-028–035 remain todo. No exclusivity inference or pilot is enabled.

## Synthetic benchmark planning — 2026-11-07

Registered draft [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md), nine todo task records
TASK-027–035, [tracker #56](https://github.com/valeesGB/MUSA/issues/56), nine task issues and six open
milestones. Documentation branch `docs/rm-003-synthetic-benchmark` starts directly
from main `29add68`; no implementation prerequisites are included in this PR.
Later FIGMA integration may require [PR #55](https://github.com/valeesGB/MUSA/pull/55) and its unmerged chain.
TASK-023–026 IDs are reserved with links to their existing branch records.
Main's older RM-002 progress below is a branch snapshot; preserve the newer
branch evidence and final gates when integrating. No downloads, generated audio,
inference, retrieval experiments, participant data or manuscript changes here.

Publication: [PR #66](https://github.com/valeesGB/MUSA/pull/66) (open for review, unmerged) against main. Planning checks passed: unique IDs, complete
registries, acyclic reciprocal dependencies, local Markdown targets, exact
local/GitHub deliverable/checklist parity and `git diff --check`. Live readback
confirms ten open unassigned issues, correct labels and milestone assignments,
six open milestones without due dates, and no milestone on the tracker. Published
documentation readback is included in final delivery verification. No application
tests or thesis build needed for this documentation-only change; no publication blocker.
Next for RM-003: review draft, then TASK-027 classifier feasibility when execution
is requested. No implementation acceptance has been met. Proposed settings and
unresolved feasibility/compatibility remain in the roadmap.

## State

Updated 2026-11-07. The [knowledge base](README.md) now groups design, datasets,
sources, evaluation, experiments and manuscript planning by purpose. Original
[status](archive/2026-11-05-status-log.md) and
[decision](archive/2026-11-05-decisions-log.md) logs remain accessible as history.

Ingestion and the offline catalog/annotation audit are implemented. The
[audit run](experiments/2026-11-05-fsld-catalog-audit.md) measures 400 proxy and
9,486 full rows, 2,936 human-annotated sounds, seven full-library duplicate-byte
pairs and ten proxy/full role differences. Separate key corrections affect
206 proxy and 1,132 full rows. Per-field eligibility and exclusions are exported;
these are annotation-based checks, not independent musical validation.

[RM-001](roadmaps/RM-001-multimodal-retrieval.md) is completed; all milestones M1 through M5 are met with passing tests and verified artifacts. The previous manuscript build report was 32 pages; this work changed no LaTeX and did not rebuild the PDF.

The separate [RM-002](roadmaps/RM-002-audio-language-judges.md) is registered as
draft with TASK-015–TASK-022 todo. It plans local, hosted and caption-based judges,
blinded top-5 pools, reliability controls and a frozen retrieval study. No judge
implementation or evaluation has started. Matched human observations are required
for agreement claims; the completed listening interface does not establish their
availability. TASK-015's survey is next.

## Completed

- 2026-11-06: Transferred the existing environment-management changes from
  `issue-26-listening-interface` onto current main: uv agent instructions,
  `uv.lock`, web dependencies in `requirements/clap.lock`, and pytest's repository-root
  import path. `uv lock --check --offline` and `uv run --no-sync pytest tests -q`
  pass (181 tests, two warnings); `git diff --check` is clean. No application
  implementation or evaluation settings changed. Delivery:
  [PR #41](https://github.com/valeesGB/MUSA/pull/41); user requested merge into
  main and a synchronized local main checkout.

- 2026-11-06: Registered draft [RM-002](roadmaps/RM-002-audio-language-judges.md),
  eight todo task records ([TASK-015–TASK-022](tasks/index.md)),
  [tracker #31](https://github.com/valeesGB/MUSA/issues/31), task issues #32–#39
  and five milestones. Added four [seed source summaries](literature/index.md).
  [Documentation PR #40](https://github.com/valeesGB/MUSA/pull/40) is open for review
  against main, unmerged, on `docs/rm-002-audio-language-judges` (planning commit
  `79e7d3c`). Planning verification passed:
  unique IDs, dependency graph, reciprocal links, eight exact acceptance/deliverable
  pairs, local Markdown targets and `git diff --check`. GitHub readback confirms
  nine open unassigned issues with requested labels/milestones and no due dates.
  No evaluation implementation or research result is implied.

- [TASK-014](tasks/TASK-014-human-listening-interface.md): [double-blind human listening interface and protocol](tasks/TASK-014-human-listening-interface.md)
  implemented via FastAPI and static web frontend (`src/musa/evaluation/web/`). Pre-computed 25-trial listening suite (`benchmarks/v1/listening_queries.json`, `benchmarks/v1/listening_trials.json`) comparing Configuration D (multimodal hybrid), Baseline B (metadata-only, ID-ordered), and Configuration A (unconstrained text-only). Includes byte-range HTTP 206 audio streaming, randomized blinding, atomic session logging, and repeatable analysis script (`scripts/analyze_listening_results.py`). All 181 unit/integration tests pass. Linked to [Issue #26](https://github.com/valeesGB/MUSA/issues/26); [PR #27](https://github.com/valeesGB/MUSA/pull/27) merged on 2026-11-06; issue #26 is closed.

- [TASK-013](tasks/TASK-013-retrieval-report.md): [reproducibility instructions and final report](design/retrieval-reproduction-v1.md)
  cover end-to-end extraction, GPU transfer, import verification, indexing, querying,
  and frozen evaluation at both proxy and full scales. All five milestones (M1–M5)
  and overall completion criteria are assessed against evidence. [PR #25](https://github.com/valeesGB/MUSA/pull/25)
  is open for review against `main`, unmerged; issue #13 remains open.

- [TASK-012](tasks/TASK-012-full-library-evaluation.md): [full-library extraction and frozen evaluation](experiments/2026-11-05-full-library-evaluation.md)
  completes all five ablations on the audited 9,486-loop library, preflighted and validated
  with 175 passing tests. Zero-frame source file `fsld:395035` retains explicit failure
  accounting in descriptors and embeddings. Strict configurations (B, D, D-no-BM25)
  achieve 100% returned compliance (49/49 slots) and 2/2 expected-empty control accuracy.
  [PR #24](https://github.com/valeesGB/MUSA/pull/24) is open for review against `main`,
  unmerged; issue #12 remains open. TASK-013 reproducibility report is next.

- [TASK-011](tasks/TASK-011-proxy-evaluation.md): [frozen real-CLAP proxy evaluation](experiments/2026-11-05-proxy-evaluation.md)
  completes all five ablations on 400 loops, 70 consistent outcomes and 2,450 timed
  retrieval samples with zero failures. All 175 tests pass. Original-request
  joint compliance at k=5 is A 13/60, B 42/60, C 36/60, D 42/60 and D-no-BM25 42/60;
  [PR #23](https://github.com/valeesGB/MUSA/pull/23) is open for review, unmerged;
  issue #11 remains open until merge. Fixed denominators retain empty/absent slots. Annotation checks remain descriptive,
  not independent validity or semantic relevance. Full scaling is frozen; TASK-012 next.
- [TASK-009](tasks/TASK-009-engine-cli.md): reusable strict Python engine and JSON
  CLI verified with 161 tests and real 400-loop CPU examples. [Evidence](experiments/2026-11-05-engine-cli.md)
  records exact Python/CLI Response equality, strict constrained retrieval and
  impossible-query diagnostics. [PR #22](https://github.com/valeesGB/MUSA/pull/22)
  is open for review against `main`, unmerged; issue #9 remains open.
  TASK-011 evaluation is next; no relevance claim.


- [TASK-008](tasks/TASK-008-bm25-fusion.md): exact catalog BM25 and complete
  eligible equal-weight RRF ranks; [verification](experiments/2026-11-05-bm25-fusion.md)
  records 158 passing tests and deterministic real-proxy traces. TASK-009 next.
  [PR #21](https://github.com/valeesGB/MUSA/pull/21) is open for review, unmerged;
  issue #8 remains open until merge.
  No semantic-quality or benchmark-performance claim.

- [TASK-007](tasks/TASK-007-strict-filters.md): strict catalog/acoustic eligibility
  with annotated-first tempo, explicit half/double, exact keys and complete
  diagnostics. [Evidence](experiments/2026-11-05-strict-filters.md): 147 tests pass;
  read-only 400-row proxy checks and impossible requests pass. Ranking integration
  remains TASK-008/009; no musical-quality claim.
  [PR #29](https://github.com/valeesGB/MUSA/pull/29) is open for review, unmerged;
  issue #7 remains open until merge.

- [TASK-006](tasks/TASK-006-dense-retrieval.md): resumable frozen CLAP extraction
  and exact cosine search. [Evidence](experiments/2026-11-05-dense-retrieval.md):
  134 tests, complete 400×512 proxy matrix, zero failures, interrupted resume,
  400 final cache hits, copied CPU encoder/query agreement and deterministic paths/scores.
  [PR #20](https://github.com/valeesGB/MUSA/pull/20) is open for review against
  `main`, unmerged; issue #6 remains open until merge.
  No semantic-quality or full-library result.

- [TASK-010](tasks/TASK-010-benchmark-protocol.md): benchmark v1 frozen with
  separate 14-request development/evaluation sets, executable A–D/D-no-BM25
  policies, conservative annotation metrics and cold/warm timing procedures.
  [Verification](experiments/2026-11-05-benchmark-freeze.md): 136 tests pass;
  all category/schema/hash checks pass. No retrieval evaluation or perceived
  relevance result. [PR #19](https://github.com/valeesGB/MUSA/pull/19) merged into `main`.


- [TASK-005](tasks/TASK-005-clap-validation.md): pinned CLAP encoder settings
  adopted after [GPU acceptance](experiments/2026-11-05-clap-gpu-validation.md).
  Both RTX A6000 GPUs pass allocation/computation; two GPU exports agree exactly;
  separate-process and copied-bundle CPU query checks pass (maximum CPU/GPU
  difference `1.30385160446167e-07`). All 127 tests pass; manifests preserve identity.
  [PR #17](https://github.com/valeesGB/MUSA/pull/17) is open for review against
  `main`, unmerged; issue #5 remains open until merge. TASK-006 extraction/retrieval
  is next; no semantic-quality or retrieval-performance claim.

- [TASK-004](tasks/TASK-004-acoustic-descriptors.md): CPU descriptor extraction,
  validated chroma extension, hash/config cache and batch CLI. [Evidence](experiments/2026-11-05-acoustic-descriptors.md):
  104 tests; two valid, identical 400-row proxy artifacts; zero field failures;
  400 computations then 400 cache hits; all source hashes preserved.
  [PR #16](https://github.com/valeesGB/MUSA/pull/16) is open for review against `main`,
  with `Closes #4`; issue #4 remains open pending merge.
  No musical accuracy or retrieval performance claim.

- [TASK-003](tasks/TASK-003-retrieval-contracts.md): versioned strict query/result/
  artifact contracts, audited catalog adapter, documented identity/defaults and
  fixtures. [Verification](experiments/2026-11-05-retrieval-contracts.md): 92 tests;
  9,486 canonical samples; all 9,886 audio copies match hashes. Ten catalog role
  differences and seven distinct-source byte-duplicate pairs are preserved.
  [PR #15](https://github.com/valeesGB/MUSA/pull/15) merged into `main` on 2026-11-05; issue #3 is closed.
  No extraction, ranking or retrieval performance claim.

- Adopted the user-requested [issue delivery workflow](../AGENTS.md#resolving-github-issues):
  verified changes are committed and pushed on a dedicated branch, then delivered
  through a PR linked to the issue. Issue closure follows merge; merging requires
  a user request. TASK-001 is published in
  [PR #14](https://github.com/valeesGB/MUSA/pull/14), merged on 2026-11-05; issue #2 is closed.

- [TASK-001](tasks/TASK-001-catalog-audit.md): implemented reusable offline audit,
  identity/provenance/eligibility tables and separate formatting corrections.
  [Acceptance evidence](experiments/2026-11-05-fsld-catalog-audit.md#acceptance-and-verification-evidence)
  links measured counts, preservation checks, 35 passing tests and two identical
  local audit bundles. All six criteria are met. [PR #14](https://github.com/valeesGB/MUSA/pull/14) is merged.

- Inspected the live open issue list and ingestion code, and saved a detailed
  [resolution plan for the first actionable issue #2](tasks/TASK-001-catalog-audit.md#detailed-resolution-plan--2026-11-05).
  The original planning inspection supplied no acceptance evidence. Its execution
  is now recorded in the [audit experiment](experiments/2026-11-05-fsld-catalog-audit.md).

- Added scoped labels to all thirteen RM-001 issues and assigned twelve task
  issues to the roadmap's five GitHub milestones. API readback verified saved
  labels/assignments, unchanged task bodies/states/assignees and no due dates.
  See [roadmap organization](roadmaps/RM-001-multimodal-retrieval.md#github-labels-and-milestones).
  RM-001 remains draft; task acceptance is still pending.

- Decomposed draft RM-001 into [tracking issue #1](https://github.com/valeesGB/MUSA/issues/1)
  and twelve task issues linked in the [roadmap](roadmaps/RM-001-multimodal-retrieval.md)
  and [task registry](tasks/index.md). Preserved TASK-001, left completed TASK-002
  unchanged, and allocated TASK-003–TASK-013. All implementation tasks remain
  `todo`, with unchecked acceptance criteria; RM-001 remains `draft`.
- GitHub CLI verified `valeesGB/MUSA` and an empty issue list before creation.
  Connector access returned 404/422. The local origin still names `bsc-thesis`
  despite the earlier rename entry below; canonical GitHub identity is MUSA.
  New local records require commit/push before GitHub blob links resolve.
- Decomposition checks passed: issue/task acceptance parity, reciprocal links,
  dependency consistency, permanent ID uniqueness, five-milestone coverage,
  local Markdown targets and `git diff --check`. Evidence is recorded in RM-001;
  no implementation acceptance or research result is implied.

- Renamed GitHub repository from `valeesGB/bsc-thesis` to `valeesGB/MUSA` and updated the local `origin` remote.
- Updated the root [README](../README.md) to present MUSA with its existing logo,
  current retrieval scope, implementation state, setup, and documentation links.
  Composition and REAPER integration remain explicitly deferred; no code or
  manuscript sources changed.

- Repository cleanup (2026-11-05): removed unused methodology/results/appendix
  scaffolds, empty bibliography, duplicate figure logos and duplicate font tree.
  Font files now share the thesis root for both engine branches. Corrected README
  assembly/bibliography guidance and source documentation's dataset path; removed
  unused configuration and imports. Retained the historical abstract PDF pending
  a reproducible standalone export workflow. All six Python tests pass.
  `make thesis` converted icons but could not build: `latexmk` is unavailable.
- Reorganized documentation and added question-based navigation, section indexes,
  state labels, source summaries and memory templates. See
  [TASK-002](tasks/TASK-002-docs-knowledge-base.md) and the
  [migration/verification record](experiments/2026-11-05-docs-reorganization.md).
- Prior dataset restoration and structured planning are recorded in the
  [download evidence](experiments/2026-11-05-fsld-download.md) and
  [historical status log](archive/2026-11-05-status-log.md).

## Active issue execution

Live GitHub readback on 2026-11-06 finds RM-001's tracker/task issues and TASK-014
issue #26 closed. TASK-014's [PR #27](https://github.com/valeesGB/MUSA/pull/27)
is merged into main. Earlier review-state entries above are historical snapshots.
RM-002 is planning only; its issues remain open and implementation is unstarted.

## Next actions

1. Begin [TASK-015](tasks/TASK-015-judge-survey.md): compare judge approaches and
   extend the verified seed literature before freezing RM-002's protocol in TASK-016.
2. Audit real human-data availability in TASK-017; TASK-014 is implemented and
   merged, but its current trials contain top-1 per system and do not label top-5 pools.
3. Confirm open research questions and university requirements in context;
   align the [writing proposal](manuscript/outline.md) when manuscript work resumes.

## Blockers and limits

No dataset download or audit blockers. The published 9,455 versus distributed
9,486 discrepancy remains unexplained. Annotation agreement and integrity checks
do not independently establish musical ground truth. Acoustic settings are frozen in [descriptors v1](design/acoustic-descriptors-v1.md); the [CLAP settings](design/clap-candidate-v1.md) are frozen; benchmark v1 is frozen in [the protocol](../benchmarks/v1/protocol.md). No stylistic relevance or retrieval performance claims have
been established by this reorganization.

TASK-010 publication: [PR #19](https://github.com/valeesGB/MUSA/pull/19) is open
against main, unmerged; issue #10 remains open until merge. Branch
`issue-10-benchmark`, implementation commit `8d3d51d`.
