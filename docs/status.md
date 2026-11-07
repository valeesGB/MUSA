# Current status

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

[RM-002](roadmaps/RM-002-audio-language-judges.md) is active. TASK-015–020's current
implementation/pilot deliverables are complete; PRs #42–#47 are open and unmerged.
[TASK-020 evidence](experiments/2026-11-06-judge-reliability-pilot.md) records local
and caption/text no-go, plus original and fresh paced hosted attempts that remain
resource-aware pending. All trials/controls are recorded with no missing work;
74 tests pass and independent raw/bundle analysis reproduces every gate. The
eligible shortlist is empty: no-go for final inference, all exact receipts block.
[PR #47](https://github.com/valeesGB/MUSA/pull/47) is open for review, unmerged;
issue #37 stays open until merge. Stop before TASK-021. Hosted reliability remains
pending, and zero usable human observations support no agreement claim. No paid
calls, final study, retrieval changes or human collection occurred.

Completed follow-up: [TASK-026](tasks/TASK-026-figma-retrieval.md), issue #54,
branch `task-026-figma-retrieval`. Full 9,486-row FIGMA extraction and standalone
retrieval complete. Fresh blinded MOSS comparison: A 20/50, D 12/50, B 7/50,
FIGMA 5/50 strong matches; assessed slots 36/28/33/33 respectively. All 133
presentations valid, cross-device consistency 10/10. Independent recount,
full-library cache replay and immutable terminal resume verified; 28 tests pass.
[Experiment](experiments/2026-11-07-figma-retrieval.md) records evidence/coverage.
[PR #55](https://github.com/valeesGB/MUSA/pull/55) is ready for review against main,
open/unmerged with #53 and its prerequisite chain disclosed. Issue #54 stays
open until merge. Final queries and TASK-021 remain gated.

[TASK-025](tasks/TASK-025-moss-default-benchmark.md) is complete: simpler MOSS
is the operational default, with one native replica on each GPU. The
[exploratory A/B/D benchmark](experiments/2026-11-07-moss-default-benchmark.md)
favors A (20/50 strong labels), then D (12/50), B (7/50). All 101 presentations
are valid; cross-device labels agree 10/10; all 150 slots and exclusions remain.
144 judging tests pass; independent raw recount and immutable terminal resume
verify the result. [PR #53](https://github.com/valeesGB/MUSA/pull/53) is ready,
open/unmerged against main; issue #52 stays open until merge. Unmerged PR #51
and its prerequisites are preserved. Prior diagnostic failures remain unchanged;
no human accuracy, exact BPM/key or final-inference claim. Retrieval default stays
unchanged; final queries and TASK-021 remain gated.

[TASK-024](tasks/TASK-024-qwen-simple-judges.md) is complete in the requested
order. [Qwen Instruct existing-task evidence](experiments/2026-11-06-qwen-instruct-existing-task.md)
records 102/102 valid outputs but no-go: coverage 37/42, repeats 8/10, order 3/10,
real-over-silence 8/10 fail. Then [simpler v2.0](experiments/2026-11-07-simple-relevance.md)
runs 62/62 valid labels per model: coverage 12/12, repeats/ID invariance 10/10 and
constructed negatives 10/10 pass for both. Qwen fails silence 8/10; MOSS fails constructed
positives 8/10. No model/target is adopted. Independent raw/artifact recounts,
fixture reconstruction and full resume verify both stages. 138 judging tests and
33 MOSS compatibility tests pass. Real-loop semantic validity remains unvalidated.
[PR #51](https://github.com/valeesGB/MUSA/pull/51) is ready for review, open/unmerged
against main; issue #50 stays open until merge. Unmerged #49/#47/#42–#46 remain
prerequisites. Future input-filter/quality changes need versioned validation.
TASK-021/final inference remain gated; no paid calls, excluded-session access or
new human data. Model agreement is not human accuracy.

Previous follow-up: [TASK-023](tasks/TASK-023-open-audio-judges.md) / issue #48 is
complete with [MOSS remediation evidence](experiments/2026-11-06-moss-structured-judge.md).
V1.5 generation-time constraints fix native output: 102/102 pilot responses valid,
zero terminal errors or missing work. The complete frozen pilot is reliability
no-go: coverage 31/42, repeats 8/10, order 8/10 and real-over-silence 2/10 fail.
Identity, silence, corruption and leakage pass. Independent raw/artifact recounts
reproduce all nine gates; full resume preserves all 102 manifests and the failed
receipt rejects final inference. 121 judging tests pass. No model is adopted.
[PR #49](https://github.com/valeesGB/MUSA/pull/49) is ready for review, open/unmerged
against main with unmerged PR #47/#42–#46 dependencies; issue #48 stays open until
merge. Earlier Qwen/FIGMA/NVIDIA/Step dispositions remain recorded. Further MOSS
quality remediation requires a versioned development change and fresh full pilot.
TASK-021 remains gated; no paid calls or new human data.

Earlier progress entries below retain their historical blocked/review states;
the current task record and this summary take precedence.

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
RM-002 execution is authorized. TASK-015 survey is complete; issues remain open pending reviewed PRs. The user excluded the existing first-try human session; no usable human ratings are currently available.

## Next actions

1. Review unmerged prerequisite PRs #42–#46 and pilot/evidence PR #47.
2. Keep TASK-021 gated off: no exact configuration has a pilot go receipt.
3. Any later remediation uses a separately versioned change, development-only
   work and a fresh full pilot; retain hosted availability as pending. Continue
   one agent/one issue at a time and collect no human data under this task.

## Blockers and limits

No dataset download or audit blockers. The published 9,455 versus distributed
9,486 discrepancy remains unexplained. Annotation agreement and integrity checks
do not independently establish musical ground truth. Acoustic settings are frozen in [descriptors v1](design/acoustic-descriptors-v1.md); the [CLAP settings](design/clap-candidate-v1.md) are frozen; benchmark v1 is frozen in [the protocol](../benchmarks/v1/protocol.md). No stylistic relevance or retrieval performance claims have
been established by this reorganization.

TASK-010 publication: [PR #19](https://github.com/valeesGB/MUSA/pull/19) is open
against main, unmerged; issue #10 remains open until merge. Branch
`issue-10-benchmark`, implementation commit `8d3d51d`.

## RM-002 execution — 2026-11-06

TASK-015 source comparison is complete: [survey](evaluation/judge-survey-v1.md). Local Qwen2-Audio and independent captions plus Qwen2.5 text judging are pilot recommendations; Gemini is conditional on verified free-only access. No paid calls authorized or made. Baseline: `uv run pytest -q`, 181 passed. TASK-016 protocol is next.

Survey delivery: [PR #42](https://github.com/valeesGB/MUSA/pull/42), open for review against main, unmerged, `Closes #32`. Issue #32 remains open. Hosted access inventory found no Gemini/Google API key, project identifier or zero-charge evidence in the process environment and no repository `.env`; no hosted inference can currently run.

TASK-016 protocol v1 is frozen before inference; [verification](experiments/2026-11-06-judge-protocol.md), seven passing tests. TASK-017 pools and TASK-018 contracts are active in isolated worktrees. Final judgments remain gated by the pilot.

Protocol delivery: [PR #43](https://github.com/valeesGB/MUSA/pull/43), open for review against main, unmerged, `Closes #33`; depends on #42. Issues remain open until merge.

TASK-018 contracts complete: [verification](experiments/2026-11-06-judge-contracts.md), 28 tests passed. Atomic runner, adapters and real smoke evidence remain TASK-019; hosted smoke has no credentials or verified free-only access.

TASK-017 pools complete: [preparation evidence](experiments/2026-11-06-judge-pools.md). Two exports match byte-for-byte; 375 slots include 257 ready memberships, 50 empty, 48 over-limit and 20 overlap-withheld. Deduplicated ready units: 49 development, 42 pilot, 137 final. No missing/corrupt sources or retrieval failures observed. No usable human observations. TASK-018 delivered in [PR #44](https://github.com/valeesGB/MUSA/pull/44), open for review and unmerged.

TASK-019 is implemented but blocked: [execution evidence](experiments/2026-11-06-judge-execution.md), 39 targeted tests pass. Local/caption real smoke judgments are malformed; hosted credentials/free-only evidence are unavailable. No pilot/final inference ran. Dedicated branch `issue-36-judge-execution`; [draft PR #46](https://github.com/valeesGB/MUSA/pull/46) is open against main, unmerged; issue #36 remains open. User preference now supersedes parallel execution: one agent and one issue at a time, stop at verified delivery or a concrete blocker.

## Latest issue #36 update — 2026-11-06

Local/caption format failures are resolved through [versioned generation-time constraints](evaluation/judge-protocol-v1.1.md). [Four real development checks](experiments/2026-11-06-structured-judge-smoke.md) are schema-valid; 58 focused tests pass. One caption case abstains pointwise but rates an identical pair, so usefulness/consistency remain unvalidated. Prior failures and the v1 freeze are preserved. TASK-019 and [draft PR #46](https://github.com/valeesGB/MUSA/pull/46) remain blocked on verified free-only hosted access and real hosted smoke. No paid calls or pilot/final inference.

## Hosted access follow-up — 2026-11-06

Credentials are available through ignored `.env`; the user confirmed Free tier
and disabled billing, recorded as a dated user attestation in private evidence.
[Hosted smoke](experiments/2026-11-06-hosted-judge-smoke.md) passed the evidence
gate but failed after two HTTP 503 responses and one timeout. No judgment or
pairwise request; 25 targeted tests pass. TASK-019 stays blocked and
[PR #46](https://github.com/valeesGB/MUSA/pull/46) draft, open and unmerged.
Next: retry bounded development smoke when service access responds; no pilot/final
study or paid fallback. Prior missing-credential reports are historical.

503 follow-up: authenticated model metadata returns 200, but original audio and
minimal text generation probes time out (30s and 20s). No proxy environment is
configured. [Diagnostics](experiments/2026-11-06-hosted-judge-smoke.md#503-investigation-follow-up)
support inference-service unavailability/slowness as the likely cause; original
503 bodies were discarded, so the specific provider reason remains unknown.
No additional acceptance, pilot or final judging; PR #46 stays draft and blocked.

Alternative-model follow-up: [3.5 Flash-Lite diagnostic](experiments/2026-11-06-hosted-judge-smoke.md#alternative-model-diagnostics)
returns one schema-valid real pointwise audio judgment in 1.813s; 2.5 Flash and
Flash-Lite reject new users (404). Frozen production model/adapter remain
unchanged. [Non-Google free/paid candidates](evaluation/hosted-judge-alternatives.md)
include NVIDIA Nano Omni (free endpoint), Qwen Omni, Voxtral and GPT-Audio-1.5.
No non-Google or paid calls; TASK-019 stays blocked pending a versioned replacement
and full acceptance, PR #46 draft/unmerged.

## Expanded self-hosted test matrix — 2026-11-06

Added the five user-requested candidates to the [test matrix](evaluation/judge-survey-v1.md#self-hosted-test-matrix-extension--2026-11-06):
Music Flamingo 2601, Audio Flamingo 3, Qwen3-Omni Thinking, Step-Audio-R1 and
Nemotron 3 Nano Omni. All local tests remain pending; AF3 reuses its existing
survey identity. The matrix records revision/access/runtime gaps, development
format/failure/resume checks and later TASK-020 reliability controls. No model
execution, downloads, paid calls or frozen study changes. TASK-019 remains
blocked; [PR #46](https://github.com/valeesGB/MUSA/pull/46) draft, open/unmerged.

## Flamingo development update — 2026-11-06

[Music Flamingo 2601 and Audio Flamingo 3](experiments/2026-11-06-flamingo-development.md)
are pinned and prepared in a separate locked uv environment. Music Flamingo
uses 15.67 GiB peak allocated VRAM, but its pointwise response truncates into
invalid JSON. Audio Flamingo 3 produces a schema-valid pointwise judgment in
14.454 s at 15.64 GiB peak allocated VRAM; both native processors reject pairwise
multi-clip conversations.
No candidate adoption or reliability result. TASK-019 remains blocked on hosted
acceptance and the new candidates' development limitations;
[draft PR #46](https://github.com/valeesGB/MUSA/pull/46) remains unmerged and issue
#36 open. Next: review versioned format/input remediation before additional
Flamingo inference; TASK-020 owns later reliability. No paid calls or pilot/final run.

## TASK-019 acceptance completed — 2026-11-06

The [v1.2 hosted replacement](evaluation/judge-protocol-v1.2.md) passes real
pointwise/pairwise checks and unchanged terminal resume. All task criteria are met;
PR #46 ready for review, unmerged, issue #36 open. [Evidence](experiments/2026-11-06-hosted-judge-v1.2.md).
No pilot/final run; musical reliability remains unvalidated.

## TASK-024 registration — 2026-11-06 (historical)

User authorized Qwen3-Omni Instruct testing first, then simpler semantic-only
judging. [TASK-024](tasks/TASK-024-qwen-simple-judges.md), issue #50, branch
`task-024-qwen-simple-judges` from unmerged PR #49. Exact public weights pinned;
download and existing-task native adapter development active. No new reliability
claim, final inference, paid calls or human collection.

TASK-026 uses strict 968/968 checkpoint coverage, official zero padding for one
zero-frame source, fresh labels and union ownership. Prior evidence is unchanged.
