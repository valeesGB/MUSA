# Project context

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
  is authorized by the follow-on execution request. Survey, protocol freeze, contracts, resumable execution,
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

## RM-002 execution requirements — 2026-11-06

The user authorized execution with GPT-6.1 Sol low-reasoning subagents, preserving frozen retrieval settings and forbidding paid hosted calls. Audit existing human sessions before planning collection. The user explicitly excluded the existing first-try session; it supplies no study evidence. Human agreement and roadmap completion remain pending until usable independent matched human observations exist.

## Execution preference — 2026-11-06

The user replaced parallel roadmap execution with one agent working on one issue
at a time, concise output and targeted checks. Subagents require a new explicit
request. The [task registry](tasks/index.md) and [status](status.md) own the active issue; stop after its verified delivery or a concrete blocker. TASK-020 execution is authorized; stop before TASK-021. No paid hosted calls remain authorized.

## Open-model follow-up — 2026-11-06

The user authorized [TASK-023](tasks/TASK-023-open-audio-judges.md): newer local
open-weight judge development, starting with Qwen3-Omni Thinking, and assessment
of MOSS-Music, FIGMA and NVIDIA Audio Flamingo. Step-Audio-R1 remains a candidate.
Keep the prior pilot intact, require a fresh candidate-specific reliability pilot,
and stop before TASK-021. No paid calls or new human collection authorized.

## Sequential judge follow-up — 2026-11-06

User authorized [TASK-024](tasks/TASK-024-qwen-simple-judges.md): test Qwen3-Omni
Instruct first, then simplify the task. A narrower relevance-only contract is a
new evaluation target; earlier no-go results remain unchanged. No final inference,
new human collection or paid calls authorized.

## Operational evaluator selection — 2026-11-07

The user selects the simpler single-audio relevance task as the default and MOSS
on both GPUs, confirming model-derived preference across A/B/D. [TASK-025](tasks/TASK-025-moss-default-benchmark.md)
implements two replicas and an exploratory benchmark on the existing ten
non-final development/pilot queries. Preserve prior diagnostic failures, final
quarantine and human-comparison restrictions. This operational choice does not
establish a validated judge go or authorize TASK-021/human collection.

## Standalone retrieval follow-up — 2026-11-07

User authorizes [TASK-026](tasks/TASK-026-figma-retrieval.md): FIGMA searches the
same complete library and retrieves five results for each of the ten existing
non-final queries. Compare against frozen A/B/D ranks with default simpler MOSS;
keep previous evidence, final quarantine and TASK-021 gates. No reranking,
paid calls, excluded-session access, new human collection or merging.
