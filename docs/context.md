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

## TASK-027 execution authorization — 2026-11-07

The user's request to solve #57 supersedes the planning-only restriction above for
bounded TASK-027 reference/model downloads and classifier inference. Its
[recorded independent validation](experiments/2026-11-07-classifier-feasibility.md)
ends in no-go: no production screening target adopted. No generation, retrieval
experiment or participant collection is authorized by this completed feasibility
step. Remaining proposed settings require TASK-028 to address feasibility gaps.

## TASK-027 reassessment authorization — 2026-11-08

User explicitly continues #57/PR #68 for an inference audit, bounded diagnostics
and a separate predeclared reference-validation version. This authorizes the
OpenMIC reference download and classifier inference in the [v2 assessment](experiments/2026-11-08-classifier-presence-feasibility.md).
Presence and exclusivity are separate questions; prompts are never reference truth.
V1 no-go means not yet validated, not general incapability. No full generation/
retrieval pilot is authorized; no generated audio has been tested in either version.

## Precision-focused follow-up authorization — 2026-11-08

The user approved a precision-focused piano/guitar follow-up, fresh independent
confirmation with sample-size planning and parallel strings-reference acquisition.
[V3](experiments/2026-11-08-classifier-precision-confirmation.md) reuses development
scores only and preserves prior evidence. A reference-eligible class may proceed
to preparation for small, independently labeled generated-domain validation;
generation prompts and classifier agreement never provide labels. No full
six-target generation/retrieval pilot or production freeze is authorized. Genuine
independent listening annotations and verified generation resources remain required.

## Classifier output-alignment requirement — 2026-11-08

The user requests MUSA-aligned classifier outputs by summing subclass scores.
Implement a separate configurable output adapter, retaining native evidence. Raw
multilabel sums may exceed one and must not be presented as calibrated probabilities.
The [default family profile](design/classifier-role-score-sums.md) is an explicit
heuristic implementation choice; FSLD chords/melody semantics and independent role
validation remain separate. This authorizes score postprocessing, not new role
truth, inherited thresholds, catalog relabeling or a full pilot.

## Aggregated musical-role validation authorization — 2026-11-08

The user requests validation of the summed MUSA role scores, beyond numerical
verification. This authorizes the [bounded FSLD reference assessment](experiments/2026-11-08-fsld-role-score-validation.md),
with source-eligible role annotations, grouped splits, fixed mapping and predeclared
threshold/uncertainty rules. Preserve existing experiment/catalog artifacts and
negative findings. This is reference annotation agreement, not new human acoustic
adjudication, generated-domain validation or a full generation/retrieval pilot.

## RM-003 alignment requirement — 2026-11-08

The user requests redesigning roadmap 3 to align with the MUSA retrieval system.
The [revised roadmap](roadmaps/RM-003-synthetic-audio-benchmark.md) owns the proposed
capability-based plan and supersedes earlier six-instrument/primary-audio-only
planning assumptions. Existing classifier results remain evidence, not role labels.
This request authorizes planning changes; it does not extend generation, inference,
participant collection or full-pilot execution scope. Specific matrix, annotation
resources and source-aware contract design remain unresolved until TASK-028/029.

## Benchmark-aligned classifier redesign — 2026-11-08

The user clarifies that classifiers themselves must be redesigned for the current
benchmark schema and contracts. [V2 design](design/benchmark-classifiers-v2.md) and
[TASK-036](tasks/TASK-036-benchmark-classifier-redesign.md) own the four-role learning,
field-producer and prediction/abstention/provenance plan. Prior sums are a baseline,
not the replacement design. This continuation updates planning; it does not claim
trained/validated new models or authorize a full synthetic pilot.

## Generated-sound validation requirement — 2026-11-09

The user removes classifier validation on other benchmarks and keeps compatible
current contract fields. This supersedes the 2026-11-08 fresh-reference validation
prerequisite: TASK-036 now covers interface/software readiness; classifiers are
validated later against actual generated sounds in
[TASK-037](tasks/TASK-037-generated-classifier-validation.md), after generation and
annotation preparation. Predictions, generator requests and independently established
audio labels remain separate. No new experiment is started by this planning update.

## Artificial-sample dataset focus — 2026-11-09

The user replaces RM-003's former M1 with M1b as the default M1 and focuses the
roadmap on generation, validation and labeling of artificially generated samples.
[TASK-036](tasks/TASK-036-benchmark-classifier-redesign.md) is now the unchecked
default M1; TASK-027 remains completed historical evidence, outside the active
sequence. [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) owns the six-stage
dataset plan and label-release criteria. Retrieval comparison/engine integration
is outside current completion scope; TASK-033 is cancelled and TASK-034 releases
samples, labels and validation evidence. Compatible fields and later validation
on generated sounds remain confirmed. No new experiment starts in this revision.
