# Project context

## RM-002 retirement — 2026-11-07

The user discontinued RM-002. Its 10 implementation PRs (#42–47, #49, #51,
#53, #55) are closed without merging; tracker/task issues #31–39, #48, #50,
#52 and #54 are closed as not planned. This cancels further delivery to main,
not the completed implementation evidence. Five RM-002 milestones are retired
without asserting milestone acceptance. Planning PR #40 remains merged.

[Preserved implementation and evidence](https://github.com/valeesGB/MUSA/tree/archive/rm-002-research-2026-11-07)
include all original branch histories and 14 uncommitted snapshots. See the
[preservation inventory](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/archive/2026-11-07-rm-002-preservation.md).
TASK-015–020 and TASK-023–026 retain completed archived evidence; TASK-021–022
are cancelled. At retirement on 2026-11-07, RM-003 was draft with #56–65 open and PR #66 merged.
The current RM-003 plan on main supersedes that historical snapshot.
Continue from main. Any FIGMA reuse must be extracted in a scoped change;
closed RM-002 PRs and their dependency chain are not integration prerequisites.
Earlier planning and review-state text below is historical where superseded here.


## Confirmed requirements

- Bachelor's thesis workspace with separate research code and manuscript source.
- Coding agents edit project files; the manuscript is viewed in VS Code.
- `docs/` provides persistent project memory.
- The abstract includes the general pipeline and both detailed retrieval
  diagrams. The user explicitly removed the former two-page limit.
- Structure the abstract under a descriptive title, with a general introduction
  and pipeline followed by a section explaining indexing and multimodal
  retrieval with the two detailed diagrams. Avoid explicit thesis-focus labels
  in the diagram legend and captions; retain icon-led visual summaries.

## Research scope

- Proposed topic from `thesis/chapters/00-abstract.tex`: assisted music production
  using multimodal RAG over audio libraries, a composition engine, and REAPER
  controlled through MCP. Working title: “MUSA: Agente per la composizione
  musicale con RAG multimodale audio-testo e controllo della DAW tramite MCP”.
- Confirmed name: MUSA — Multimodal Understanding and Sound Arrangement.
- Research questions and expected contribution: TODO.
- Retrieval work is tracked in [RM-001](roadmaps/RM-001-multimodal-retrieval.md).
  Confirmed first deliverable: reusable Python retrieval engine and CLI accepting
  English-only semantic text and explicit musical constraints. Build incrementally
  on the 400-loop FSLD proxy, then evaluate on the full library. The
  [download record](experiments/2026-11-05-fsld-download.md) reports 9,486 WAV
  files with verified integrity; annotation provenance and conservative eligibility are now
  [audited](experiments/2026-11-05-fsld-catalog-audit.md); musical correctness is
  independently unvalidated.
- Confirmed resource/evaluation choices for RM-001: this workstation’s two RTX A6000 GPUs
  for TASK-005 (replacing the unspecified external environment), portable
  extraction artifacts, automatic evaluation only. Perceived stylistic relevance
  remains unvalidated without independent judgments.
- Confirmed follow-on evaluation planning (2026-11-06):
  [RM-002](roadmaps/RM-002-audio-language-judges.md) studies local, hosted and
  caption-based audio-language judges using audited listening queries and blinded
  top-5 pools. Register the draft roadmap and TASK-015–TASK-022 now; implementation
  remains unstarted. Survey, protocol freeze, contracts, resumable execution,
  reliability controls, human/model comparison and reporting are planned.
  Human agreement requires validated independent matched human data; TASK-014's
  completed interface and top-1 trials do not establish data availability or top-5
  human relevance labels. No model or scoring protocol is adopted by registration.
  This additional study preserves RM-001's historical automatic-only scope.
- LLM query interpretation, reference-audio queries, composition, and REAPER
  integration are deferred beyond the first retrieval task. The user-selected [CPU acoustic baseline](design/acoustic-descriptors-v1.md) is implemented and verified on the proxy;
  [CLAP settings](design/clap-candidate-v1.md) are adopted after GPU/CPU validation;
  BM25 and fusion remain proposals pending implementation/experiments.

## Requirements to confirm

- University template, citation style, and submission format.
- Manuscript language, deadline, supervisor, and degree programme.
- Full-library automatic evaluation used the [frozen proxy settings](experiments/artifacts/proxy-evaluation-v1/scaling.json)
  in TASK-012; independent semantic judgments were outside RM-001's scope.
  For RM-002, model/provider versions, access/budget, rubric anchors, splits,
  controls, sample sizes and thresholds remain TODO for TASK-015/016;
  actual matched human-data availability must be audited before agreement claims.

The generic LaTeX layout is a starting point, pending university requirements.

## Related records

[Knowledge base](README.md), [current status](status.md), [decisions](decisions.md),
and [dataset specification](datasets/fsld.md). The [catalog audit](experiments/2026-11-05-fsld-catalog-audit.md)
traces the older 9,455 count to published sources; the discrepancy relative to
9,486 archive files remains unresolved. Field eligibility supports annotation-based
checks and does not establish independently validated musical correctness.

## Synthetic benchmark planning — 2026-11-07

User requests draft [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md): generated audio,
pretrained classifier screening and acoustic measurements for retrieval evaluation,
starting with silver labels and preparing blinded human listening validation later.
This delivery authorizes documentation and GitHub publication only. No downloads,
generation, classifier inference, retrieval experiments or participant collection.
TASK-027–035 remain todo; technical settings are proposed until TASK-028 freezes
them after independent classifier feasibility. Preserve existing FSLD artifacts,
retrieval defaults, previous judge evidence and final-evaluation gates. Listening
preparation supplies no human-validated labels. The roadmap owns detailed settings.
Follow-up judge/FIGMA work lives in unmerged [PR #55](https://github.com/valeesGB/MUSA/pull/55)
and its disclosed prerequisites; main's older RM-002 summary is a branch snapshot.

## Current RM-003 scope — 2026-11-09

RM-003 delivers generation, labeling and validation of artificial audio samples.
TASK-036 is default M1; compatible fields remain intact and classifier validation
happens later on generated sounds in TASK-037. Retrieval comparisons and validation
on other benchmarks are outside scope. PR #68 remains separate and unmerged.

## Generated-audio protocol acceptance — 2026-11-09

The user requested finalization of TASK-028's 48-attempt proposal. Adopt the
[protocol v1](evaluation/generated-audio-protocol-v1.md) settings and descriptive
reporting rules. Explicitly defer unconfirmed independent annotation resources to
TASK-035/037's resource addendum before acquisition. This completes protocol
readiness while generated-audio validation stays pending; M5/M6 still require
independent evidence. Generator selection remains TASK-030, contracts TASK-029.

## TASK-030 execution scope — 2026-11-09

The user-selected implementation plan adopts Stable Audio 3 Medium for resumable
generation and a separate bounded diagnostic smoke. Full 48-attempt collection
remains TASK-032. [Design](design/audio-generation-v1.md) owns runtime pins and
reproduction; missing checkpoint access is a blocker, with no model substitution.

## RM-003 automatic assessment scope — 2026-11-09

The user-selected #70 plan replaces independent annotation requirements for M5/M6
with automatic technical assessment and release of existing evidence. No new model,
training or listening collection. Musical accuracy remains unassessed. The
[amendment](evaluation/generated-automatic-assessment-v1.md) supersedes earlier
independent-resource gates for this delivery; optional listening materials remain.

## Current RM-003 prompt-label and coherence scope — 2026-11-09

The user confirms the intended pipeline: prompts specify characteristics; those
characteristics supply prompt-derived dataset labels; automatic analysis checks
audio coherence with them. Independent human labels are not required. Preserve
request provenance, measurements and coherence states separately. The
[repurposed roadmap](roadmaps/RM-003-synthetic-audio-benchmark.md) supersedes earlier
RM-003 completion scope: TASK-037 establishes integrity, TASK-038 adds prompt-label
export/coherence, and TASK-034 releases both. No new execution is part of this
planning update; existing independent validation receipts remain null.

## Expanded local release scope — 2026-11-09

The user authorizes TASK-034/#64 execution at 192 attempts: preserve the original
48 and generate 144 separate attempts with two frozen phrasings and seeds 42–45.
Keep original generation settings and descriptive coherence rules. Package locally
without audio upload/public redistribution. [Release design](design/generated-release-v1.md).

## RM-003 completion and automatic-only follow-up — 2026-11-10

The user authorizes merging completed RM-003 into main and creating a separate roadmap to strengthen automatic evaluation without human listening. TASK-039 is explicitly removed and retained only as cancelled. No listening or participant collection is in the new scope; controlled-reference evidence and automatic agreement must remain distinct.

## RM-005 single-instrument retrieval — 2026-11-18

The user retired RM-004 and selected [RM-005](roadmaps/RM-005-single-instrument-generated-retrieval.md)
for the next experiment. The new pilot uses artificially generated audio
samples and one instrument target per prompt and query. Start from main.
[Retirement record](archive/2026-11-18-rm-004-retirement.md).
The roadmap owns proposed resources, reference choices and protocol gates.

## RM-006 instrument and production effect retrieval — 2026-11-19

[RM-006](roadmaps/RM-006-instrument-effect-retrieval.md) follows RM-005 on the roadmap development branch.
The study crosses four solo instruments with five production conditions and
compares CLAP, MuQ-MuLan Large and CLaMP 3 SAAS. Generation prompts supply
the requested instrument and effect labels. Audible effect presence remains
unverified. The [frozen protocol](evaluation/instrument-effect-protocol-v1.md)
owns the generation and evaluation design.

## RM-007 controlled synthetic music production retrieval — 2026-11-21

[RM-007](roadmaps/RM-007-controlled-synthetic-retrieval.md) ([Issue #116](https://github.com/valeesGB/MUSA/issues/116))
builds a controlled CPU-synthesized benchmark (NumPy/SciPy/`soundfile`, `48 kHz`
mono `FLOAT` WAV) crossing 25 dry profiles across percussion, synth bass, and
synth pluck (loops and one-shots) with five production effects for 125
conditions and 375 clips (`125` development, `250` held out). Each canonical
English prompt selects the deterministic render recipe, derives structured
ground-truth labels, and queries CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS.
Perceived realism remains unmeasured. The
[frozen protocol](evaluation/controlled-synthetic-protocol-v1.md) owns the
recipes, prompts, splits, pins, and scoring rules.

## RM-008 REAPER MCP planning — 2026-11-20

Registered draft [RM-008](roadmaps/RM-008-reaper-mcp-integration.md)
([Tracker #126](https://github.com/valeesGB/MUSA/issues/126)) and four todo tasks
(`TASK-059`–`TASK-062`, Issues #127–#130; `TASK-056`–`TASK-058` belong to
[RM-007](roadmaps/RM-007-controlled-synthetic-retrieval.md)).
The draft evaluates reusing an existing Python + Lua-bridge REAPER MCP server
against building a custom server, proposing upstream reuse plus a thin MUSA
retrieval MCP wrapper subject to `TASK-059`'s macOS feasibility gate. Planning
only: no REAPER MCP server, SDK, or implementation is adopted yet, and frozen
`RM-001`/`RM-005`/`RM-006` scope remains unchanged.

## RM-009 LLM query planner and lightweight composition engine planning — 2026-11-22

Registered draft [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md)
([Tracker #141](https://github.com/valeesGB/MUSA/issues/141)) and five todo tasks
(`TASK-064`–`TASK-068`, Issues #142–#146) following the 2026-11-22 integration memo
in [REAPER MCP integration design v1](design/reaper-mcp-integration-v1.md).
The user selected a provider-agnostic OpenAI-compatible HTTP LLM backend over `requests`
(plus an offline mock backend), a lightweight deterministic composition engine
(section/bar-grid scheduling, playrate distortion selection, and default role mix without
chroma/spectral cross-track scoring), exposure via both `musa-compose` CLI (one-shot and
interactive listen-and-revise) and a read-only `musa_compose_plan` helper tool in `musa-mcp`,
and task-by-task PR delivery. Planning only: no planner or composition implementation has
started yet; frozen `RM-001`–`RM-008` artifacts and the 18-tool `musa-v1` REAPER profile
remain unchanged.
