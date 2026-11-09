# Decisions by topic

## State

Current summary of recorded choices, updated 2026-11-05. The complete
[dated log](archive/2026-11-05-decisions-log.md) is retained; its older statements
are historical where later choices supersede them. Proposed model/extraction/
ranking settings remain in design and RM-001, not confirmed implementation facts.

## Project and memory

- **2026-11-06 — Python environment management:** retain the existing branch's
  uv instructions and lockfiles when synchronizing with main. Use uv for environment
  management and running checks; include the listening server's web dependencies
  in the CLAP lockfile and the repository root in pytest's import path. This
  preserves the user's local setup changes; application behavior is unchanged.

- Use MUSA — “Multimodal Understanding and Sound Arrangement”: user-approved name.
  [2026-11-02 entry](archive/2026-11-05-decisions-log.md#2026-11-02--project-name).
- Separate implementation (`src/`), manuscript (`thesis/`) and memory (`docs/`)
  for continuity. [Initial structure](archive/2026-11-05-decisions-log.md#2026-11-02--initial-repository-structure).
- Keep permanent RM/TASK IDs, registries, evidence and completed/superseded records;
  the user requested resumable planning across sessions.
  [2026-11-05 entry](archive/2026-11-05-decisions-log.md#2026-11-05--structured-roadmap-and-task-memory).
- **2026-11-05 — Knowledge-base organization:** adopt the question-based
  [hub](README.md) and purpose-specific indexes requested in the migration plan.
  Reason: mixed note roles and old proposals obscured current guidance. Context
  owns scope, decisions rationale, design explanations, plans execution, and
  experiments measured evidence. Keep historical bodies, label supersession,
  and link replacements. [TASK-002](tasks/TASK-002-docs-knowledge-base.md) and
  [migration evidence](experiments/2026-11-05-docs-reorganization.md).

- **2026-11-05 — GitHub organization:** use one `roadmap:rm-001` label across
  the roadmap issues, `epic` for the tracker, and area labels for work domains;
  reuse `documentation` for the final report. Match GitHub milestones to RM-001's
  five existing milestones so issue filtering and progress match the local plan.
  Dates and assignees remain unset; labels do not adopt the draft for execution.
  [Organization and verified assignments](roadmaps/RM-001-multimodal-retrieval.md#github-labels-and-milestones).

- **2026-11-05 — Issue delivery workflow:** user requires a pull request linked
  to the issue whenever an issue is solved. Use a dedicated branch, verified
  commits and push, and a closing reference in the PR description; keep the issue
  open until merge and do not merge without a user request. This makes the
  implementation reviewable before issue closure. The durable agent rule lives in
  [AGENTS.md](../AGENTS.md#resolving-github-issues).

## Retrieval scope and evaluation

- **2026-11-06 — Register a separate judge-evaluation roadmap:** user requested
  [RM-002](roadmaps/RM-002-audio-language-judges.md) and eight task issues covering
  local, hosted and caption-based judges. Preserve RM-001's historical first-deliverable
  scope and frozen retrieval settings; this is a follow-on study. Keep the roadmap
  draft, tasks todo and issues open while publishing planning in a dedicated PR
  without closing references. Reason: registration supplies no implementation or
  musical-quality evidence. Survey and protocol tasks own later model/rubric choices;
  validated matched human data are required for agreement claims. Seed source notes
  support the survey and do not select judges.

- First deliver a reusable Python engine/CLI for English text and explicit
  constraints, using external offline GPU extraction and automatic evaluation.
  These are user choices; LLM interpretation, reference-audio input, composition
  and REAPER integration are deferred. Independent judgments are required before
  claiming stylistic NDCG or semantic Recall@k.
  [2026-11-05 scope decision](archive/2026-11-05-decisions-log.md#2026-11-05--first-retrieval-deliverable-and-evaluation-scope).
- The 2026-11-04 [evaluation/dataset proposal](archive/2026-11-05-decisions-log.md#2026-11-04--multimodal-rag-evaluation-metrics-and-dataset-selection)
  supplies candidate metrics and A–D comparisons. Its broader semantic-quality
  targets and DAW workflow are superseded for the first deliverable by the scope
  above. Predictions are not results. [Current evaluation notes](evaluation/index.md)
  preserve them with explicit limits; [RM-001](roadmaps/RM-001-multimodal-retrieval.md)
  owns detailed planning; execution is now active, with later technical
  proposals still provisional.

- **2026-11-05 — Retrieval contracts v1:** adopt `top_k=5`, relative tempo
  tolerance `0.04`, annotated BPM before estimated, explicit opt-in half/double,
  exact normalized keys, inclusive acoustic bounds and strict missing-value
  exclusions only for requested constraints. These make explicit requests stable
  without silently broadening them; no performance claim motivates these defaults.
  Rank by declared score descending and canonical ID ascending for deterministic
  ties; unused score components are null. Use `fsld:<sound_id>` to unify proxy/full
  membership without collapsing distinct sounds sharing audio bytes. Preserve
  catalog-specific labels and eligibility independently. Use versioned JSON
  manifests, Parquet table envelopes and floating `.npy` matrices with explicit
  ordered IDs/hashes and failure accounting for portable offline work. Details and
  rationale: [contract](design/retrieval-contracts-v1.md); acceptance evidence:
  [verification](experiments/2026-11-05-retrieval-contracts.md).

- **2026-11-05 — Acoustic baseline v1:** adopt the user-selected librosa 0.11.0
  CPU baseline: whole-loop float64, channel mean, 22,050 Hz soxr_hq, fixed
  spectral settings, BPM/chroma/LFER/centroid/RMS. Preserve amplitude and sources.
  Hash verified byte snapshots before cache lookup; keep identity outside reusable
  numerical entries; retry failed fields and retain explicit failures. This makes
  extraction reproducible and portable without assuming musical correctness.
  [Exact settings/rationale](design/acoustic-descriptors-v1.md) and
  [acceptance observations](experiments/2026-11-05-acoustic-descriptors.md).

- **2026-11-05 — TASK-005 execution resources and candidate protocol:** use this
  workstation’s two RTX A6000 GPUs in place of the unspecified external machine;
  infer on one GPU and preserve portable artifacts and local CPU query checks.
  Implement the official music checkpoint as a pinned candidate with deterministic
  center cropping/repeat-pad and exact tokenizer settings. The official music
  recommendation motivates testing, not adoption; CPU-only evidence cannot freeze
  the final encoder. [Candidate rationale](design/clap-candidate-v1.md),
  [acceptance record](tasks/TASK-005-clap-validation.md).

- **2026-11-05 — Adopt CLAP encoder v1 for TASK-006:** freeze the pinned official
  music checkpoint, HTSAT-base without fusion, deterministic 48 kHz mono
  quantization/repeat-pad/center-crop, 77-token pinned RoBERTa, float32 evaluation
  and L2 normalization described in [encoder v1](design/clap-candidate-v1.md).
  Rationale: official music guidance plus two real GPU passes with identical
  outputs, valid portable manifests, and CPU query agreement (maximum difference
  `1.30385160446167e-07`, within `atol=1e-4, rtol=1e-4`). Both workstation GPUs
  pass CUDA allocation/computation. [Measured evidence](experiments/2026-11-05-clap-gpu-validation.md).
  Preserve the existing configuration hash/tag; this changes adoption state,
  not numerical settings. Semantic quality and crop/fusion quality remain unmeasured.

- **2026-11-05 — Dense extraction and exact ranking:** retain frozen CLAP settings;
  bind resumable state to ordered sample records/config/tokenizer and use verified
  audio-hash/config cache entries with integrity receipts. This prevents accidental
  stale reuse while preserving work across interruption. Rank all eligible unit
  vectors by float64 dot product, then canonical ID; validate returned paths.
  [Design](design/dense-retrieval-v1.md), [proxy acceptance](experiments/2026-11-05-dense-retrieval.md).
  No semantic-quality conclusion follows.

- **2026-11-05 — Lexical/fusion v1:** adopt text_tags-only Unicode tokenization,
  BM25 k1=1.2/b=0.75 with full-catalog statistics and positive IDF, and equal-weight
  RRF k=60 on all eligible ranks including zero lexical scores. Established
  defaults avoid evaluation tuning; canonical ties ensure repeatability. Missing
  dense coverage fails explicitly. [Exact policy and primary references](design/lexical-fusion-v1.md).

- **2026-11-05 — Benchmark v1:** adopt balanced 14-request development and
  14-request evaluation suites as small diagnostic probes, fixed numeric acoustic
  thresholds without adjective-validity claims, full-candidate RRF60, and ID-only
  constraint-only baseline ordering. Fixed-slot denominators expose abstention and
  failures; conditional annotation agreement remains separately coverage-qualified.
  Freeze content hashes before final comparisons, with separate process-cold and
  warm encoding/retrieval timing. [Protocol/rationale](../benchmarks/v1/protocol.md),
  [verification](experiments/2026-11-05-benchmark-freeze.md).

## Data and provenance

- Use FSLD first; secondary datasets remain deferred. The historical 200–500
  starter range is now a 400-loop proxy followed by the full library.
  [Original selection](archive/2026-11-05-decisions-log.md#2026-11-04--multimodal-rag-evaluation-metrics-and-dataset-selection).
- Keep proxy/full audio trees separate, sharing annotations and metadata, to
  support both prototyping and full-library evaluation without path collisions.
  Use resumable full downloads and selective HTTP Range proxy ingestion.
  [Dual data layout](archive/2026-11-05-decisions-log.md#2026-11-05--dual-dataset-architecture-proxy-and-full-dataset-separation)
  and [selective ingestion](archive/2026-11-05-decisions-log.md#2026-11-05--data-engineering-architecture-and-http-range-selective-proxy-ingestion).
- The [audit](experiments/2026-11-05-fsld-catalog-audit.md) replaces unsupported
  blanket ground-truth claims with measured provenance and eligibility. Published
  9,455 and distributed 9,486 counts still differ without a verified explanation.

### FSLD audit and corrections

- **2026-11-05:** retain original catalogs/audio/annotations and existing IDs;
  export only confirmed key-formatting changes separately. Normalize `min`/`minor`
  and `maj`/`major`, trim whitespace/case and reject invalid or missing tonic/mode.
  Raw evidence and [source interpretation](literature/fsld-2020.md) distinguish
  unknown/no mode from major; neither supports changing voting or aggregation.
- Keep any-tempo flags, tied votes, upper-middle BPM, independent first key/mode
  selection, role priority and proxy/full membership policies unchanged. Correct
  the loader documentation to describe actual behavior; retain uncertainty in
  provenance and field-specific exclusions rather than inventing source consensus.
- Adopt `fsld-conservative-1` for annotation-based checks: common available-audio,
  traceable-identity, discard/cut requirements; role needs complete unanimous source
  flags and one supported role; BPM needs exact finite positive agreement and all
  tempo flags true; key needs each record's own identical valid pair. Count single
  annotations explicitly. Require the six documented source flags, retaining absent
  optional `other`; text-valued `other` excludes role evaluation. No tolerance or
  independent musical validity is implied. [Exact policy and evidence](experiments/2026-11-05-fsld-catalog-audit.md).
- Preserve byte-duplicate groups for later split design. Canonical derived identity is now defined in
  [TASK-003](tasks/TASK-003-retrieval-contracts.md), preserving legacy IDs.
  Perceptual duplicate analysis remains deferred to future scoped work.

## Manuscript and presentation

- Retain the five-chapter writing plan with roughly 40 pages and a 10-page
  experimental chapter as a recorded planning choice; institutional rules remain
  to confirm. [2026-11-04 entry](archive/2026-11-05-decisions-log.md#2026-11-04--thesis-structure-and-40-page-budget-allocation)
  and [outline](manuscript/outline.md). Its broader workflow needs scope alignment.
- The abstract includes the general pipeline and two retrieval diagrams, with a
  descriptive title and separate overview/retrieval sections. The user lifted
  the former two-page limit and removed explicit thesis-focus legend/caption
  labels. [Expanded abstract](archive/2026-11-05-decisions-log.md#2026-11-02--expand-the-abstract-with-retrieval-diagrams)
  and [two-section decision](archive/2026-11-05-decisions-log.md#2026-11-02--two-sections-within-the-abstract)
  supersede the [two-page limit](archive/2026-11-05-decisions-log.md#2026-11-02--two-page-abstract-and-pipeline)
  and focus-label part of the [visual emphasis proposal](archive/2026-11-05-decisions-log.md#2026-11-02--visual-emphasis-and-retrieval-diagrams).
- Native TikZ layouts with individual SVG icons replace the initial whole-diagram
  SVG approach. [Icon decision](archive/2026-11-05-decisions-log.md#2026-11-02--pipeline-with-individual-svg-icons).
  The [detailed retrieval chapter](archive/2026-11-05-decisions-log.md#2026-11-02--detailed-retrieval-proposal)
  describes proposals; diagram presence is not implementation evidence.
- The later chapter assembly supersedes the initial consolidated-manuscript
  convention; preserve chapter sources. See the
  [status history](archive/2026-11-05-status-log.md) and the earlier
  [consolidation choice](archive/2026-11-05-decisions-log.md#2026-11-02--consolidated-manuscript).
  The [frontispiece entry](archive/2026-11-05-decisions-log.md#2026-11-05--frontispiece-typography-hierarchy-and-official-metadata)
  records removal of the abstract from main assembly; standalone export page
  indices are historical and must be checked in [export instructions](manuscript/exports.md).
- Latest recorded frontispiece uses the logo above a two-line title, at `3.0em`,
  with tighter title/logo spacing. This supersedes the inline lockup and `4.8em`
  iterations. [Final spacing](archive/2026-11-05-decisions-log.md#2026-11-05--tightened-vertical-spacing-between-logo-and-title),
  [logo scale](archive/2026-11-05-decisions-log.md#2026-11-05--refined-title-interline-spacing-and-musa-logo-scale),
  [earlier placement](archive/2026-11-05-decisions-log.md#2026-11-05--logo-placement-above-title-without-punctuation),
  [earlier lockup](archive/2026-11-05-decisions-log.md#2026-11-05--title-page-and-header-styling-with-musa-logo-lockup).
- Acknowledgments use the requested Minecraft font and Julian Gough End Poem in
  a separate chapter. [Recorded implementation](archive/2026-11-05-decisions-log.md#2026-11-05--acknowledgments-chapter-with-minecraft-font-and-julian-goughs-end-poem).
  Historical licensing and institution-format assertions are not reverified here;
  the [initial format](archive/2026-11-05-decisions-log.md#2026-11-02--initial-manuscript-format)
  remains provisional pending confirmed requirements.

## Related records

[Knowledge base](README.md), [context](context.md), [current status](status.md),
[archive index](archive/index.md).

- **2026-11-05 — Freeze proxy-to-full evaluation settings:** retain benchmark v1,
  all five ablations, adopted encoder/descriptors/BM25/RRF and exact cold/warm CPU
  repetitions for full scaling. No settings were chosen from evaluation outcomes;
  D remains the established production configuration. Reason: comparable runs with
  explicit missing slots, field eligibility and uncertainty, without a required
  performance gain. [Measured proxy evidence](experiments/2026-11-05-proxy-evaluation.md)
  and [frozen scaling record](experiments/artifacts/proxy-evaluation-v1/scaling.json).

## Separate synthetic benchmark planning — 2026-11-07

Register [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) as draft with nine todo tasks.
The user chooses automatic silver-label screening first and listening preparation
for later; independent classifier reference validation must precede protocol freeze.
This avoids treating generator requests or classifier agreement as ground truth.
Publish planning without closing execution issues. No generator, threshold,
instrument matrix or runtime is adopted by registration; those remain proposals.
Preserve earlier studies and final gates. Use a branch from main to keep this PR
documentation-only; audit unmerged FIGMA prerequisites before later integration.

## Classifier feasibility gate — 2026-11-07

TASK-027 completes via **no-go** for adopting the six-target screen. Retain all
original targets and negative evidence; no production target or screening threshold
is frozen. Rationale: [independent reference diagnostics](experiments/2026-11-07-classifier-feasibility.md)
show missing target coverage, non-exhaustive annotation semantics, small held-out
support and poor transfer for some classes. TASK-028 must explicitly stop or specify
new independently labeled coverage and acceptance evidence before any adoption.
This decision does not assert general classifier failure or alter retrieval defaults.

## Classifier reassessment — 2026-11-08

The user corrects the inference from v1: **not yet validated**, not classifiers
incapable. Its complete six-target requirement could not pass on IRMAS regardless
of model scores. Preserve v1 bytes and negative findings; mark inspected held-out
data exploratory. Use [v2](../benchmarks/classifier-feasibility-v2/protocol.json)
for class-specific presence assessment with explicit positive/negative/unknown
annotations, grouped splits, expanded development-only thresholds and predeclared
uncertainty gates. This supersedes interpreting the 2026-11-07 adoption no-go as
a capability verdict. Exclusivity, strings sections and generated-domain adoption
require separate evidence; no full pilot is enabled.

## Precision-focused confirmation design — 2026-11-08

Following the user's approval, [v3](../benchmarks/classifier-feasibility-v3/protocol.json)
maximizes development recall subject to precision/support constraints, with explicit
abstention. Use fresh artists/recordings excluding all v2 references, fixed 120/120
primary strata and a predeclared four-pair uncertainty family. Derive standardized
50/50 precision uncertainty from TPR/FPR components rather than claiming unknown
prevalence or exact binomial precision for a case-control sample. Existing F1
thresholds are paired descriptive comparators, never held-out tuning. This isolates
operating-point policy from new-data effects without erasing prior negative results.
A source/metadata access audit does not validate strings audio, and a reference
pass cannot establish generated-domain validity. No full pilot is enabled.


V3 outcome: three model/class pairs meet the reference gate, while PANNs guitar
abstains. Their thresholds equal v2 F1; retain the absence of a new operating-point
benefit. Reference eligibility permits only the separately planned generated-domain
diagnostic, conditional on verified generation resources and independent listeners.
Do not generalize 50/50 reference precision to unknown deployment prevalence or
promote the PANNs guitar descriptive comparator after observing confirmation.

## Classifier role-score aggregation — 2026-11-08

Implement the user's requested raw subclass summation in a separate, versioned
[adapter](design/classifier-role-score-sums.md), matching native labels by name and
retaining per-label contributions/unmapped scores. Use instrument-family proxies
as the configurable default; do not equate instrument identity with FSLD chords or
melody. Leave unsupported fx/other groups null and native failures null. Reject
missing labels/invalid vectors rather than silently inserting zeros. Preserve sums
above one without clipping, normalization, argmax or old-threshold reuse: overlapping
sigmoid outputs are not disjoint probabilities. This changes output representation,
not retrieval defaults, native inference or established validation evidence.

## Role-score validation protocol — 2026-11-08

Use [frozen FSLD role-eligible references](datasets/fsld-role-validation.md) to test
the requested subclass sums against musical-role annotations, instead of reusing
instrument-presence labels as role truth. Split uploader/duplicate-byte components,
cap per-role/uploader contributions, freeze the existing mapping and fit thresholds
only on development. Include raw candidates above one and report cluster uncertainty,
coverage and all failures. Preserve the original failed development pass and isolate
native exceptions by recreating model state before the next clip; do not retry/drop
failed clips or change preprocessing after outcomes. Complete-inference adoption
failure and role-discrimination evidence are distinct; neither proves global
classifier incapability. No role or retrieval default is adopted from registration.


Role-validation outcome: [FSLD evidence](experiments/2026-11-08-fsld-role-score-validation.md)
fails acceptance for the current sums on all four tested roles. Keep the adapter
experimental and preserve negative findings; do not adopt fitted role thresholds
or change retrieval/catalog labels. This is a profile/domain-specific assessment,
not a general classifier incapability claim. Independent future confirmation must
use untouched groups; short-clip handling also requires explicit validation.

## RM-003 retrieval alignment — 2026-11-08

Redesign [RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) in place, retaining
permanent IDs and TASK-027 evidence. The user requires alignment with MUSA retrieval;
the proposed plan follows its four role values, text/catalog/acoustic inputs and
existing A/B/C/D/D-no-BM25 behavior. Reason: instrument-presence labels cannot
stand in for musical function, and an audio-only primary study cannot assess the
complete metadata/filter/fusion path. FIGMA becomes an optional extension.

Make synthetic identity/nullable metadata integration an explicit TASK-029/031
gate: current contracts are FSLD-specific, so assuming synthetic compatibility or
fabricating FSLD IDs would hide required implementation. Keep catalog-visible
metadata separate from evaluation labels and exclude generation/screen targets
from primary inputs. TASK-028 must freeze independent evidence availability or
an explicit limited scope/stop; no failed role threshold is adopted. Detailed
matrix/settings remain proposals and this documentation change enables no pilot.

## Classifier architecture aligned with benchmark contracts — 2026-11-08

Following the user's correction, make classifier redesign an explicit M1b/TASK-036
workstream before RM-003 protocol freeze. [Proposed v2](design/benchmark-classifiers-v2.md)
learns musical function for the current four Role values and separates native
instrument diagnostics, descriptors, unsupported key estimation and predicted
metadata from independent labels. A typed prediction adapter alone cannot fix the
failed family-sum semantics. Preserve existing API/evidence and require fresh grouped
confirmation plus explicit domain-specific promotion gates; no new model/threshold
is adopted by this planning change.

## Defer classifier validation to generated sounds — 2026-11-09

The user explicitly rejects further classifier validation on another benchmark.
Retain compatible Role/Query/Descriptors and prediction fields, including nullable
validation receipts. [TASK-036](tasks/TASK-036-benchmark-classifier-redesign.md)
checks implementation behavior only; remove fresh external-reference/trained-head
acceptance as a prerequisite for generation.
[TASK-037](tasks/TASK-037-generated-classifier-validation.md) assesses classifiers
after TASK-032 generates the sounds and TASK-035 prepares annotations.

Reason: validate on the intended generated domain later, without blocking dataset
construction on another benchmark campaign. Historical findings stay intact;
software conformance is not accuracy, and generation intent is not a reference
label. Protocol/model/threshold tuning, if used, stays within generated development
groups; later confirmation and promotion require separate audio-based evidence.
This supersedes the external-reference gate in the 2026-11-08 architecture decision.

## RM-003 becomes a generated-sample dataset roadmap — 2026-11-09

At the user's request, replace former M1 evidence assessment with former M1b
software readiness, now named M1. Keep TASK-027 done as history and remove it from
active prerequisites; TASK-036 retains its permanent ID and stays todo.
[RM-003](roadmaps/RM-003-synthetic-audio-benchmark.md) now ends in a versioned
generated-audio collection, field-level labels and validation evidence.

Reason: generation, labeling and validation are the deliverable; retrieval
comparisons and production engine migration would add unrelated completion gates.
Cancel TASK-033 within this scope, preserving its proposal; refocus TASK-034 on
dataset release and TASK-037 on independent labeling, classifier/sample validation
and final label provenance. No new roadmap/task IDs replace historical records.
Retain compatible fields, explicit unknowns and the exclusion of external-benchmark
validation. This supersedes the earlier retrieval-focused milestone sequence.
