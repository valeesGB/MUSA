# Decisions by topic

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

## Adopt generated-sample roadmap — 2026-11-09

The user replaces former M1 with classifier-interface readiness, now default M1,
and focuses RM-003 on generation, labeling and validation. Keep compatible fields;
validate classifiers on actual generated sounds later. TASK-033 is cancelled;
TASK-034 releases dataset/label evidence. Publish this planning independently of
PR #68: its implementation and experimental artifacts must not enter main here.

## PR retirement disposition — 2026-11-09

User approved updating/merging PR #67 and closing PR #68 without merge. PR #67
retains RM-002 retirement documentation while preserving current RM-003 files.
PR #68's exact head `14d6adf052e854c06278c2e93f1c83d7593e50c8` is preserved on
`archive/classifier-research-pr-68-2026-11-09` and the original branch; future reuse
requires a separately scoped change. Neither retired implementation enters main.

## Experimental role candidate — 2026-11-09

For TASK-036 adopt fixed musical-function CLAP descriptions and unconditional
abstention as an experimental software candidate. This reuses the pinned encoder
without training or threshold selection and retains complete cosine scores while
preventing premature labels. Representation is shared with retrieval. Both validation
receipts remain null. [Design](design/benchmark-classifiers-v2.md) owns the fixed
policy; [software observations](experiments/2026-11-09-screening-interface.md) do not
establish quality. TASK-037 owns generated-audio validation and later policy adoption.

## TASK-028 budget and resource state — 2026-11-09

The user selected a 48-attempt proposal and explicitly reports that independent
labeling resources are not confirmed. [Protocol proposal](evaluation/generated-audio-protocol-v1.md)
owns the proposed strata, duration, seeds and analysis conventions. Keep TASK-028
in progress until its freeze gates are resolved; do not presume annotators, collect
labels or replace independent evidence with requests/predictions. PR #73 was merged
at the user's request; TASK-036 is accepted and #69 closed.

## Freeze protocol v1 with deferred annotation resources — 2026-11-09

The user's “ok finalize it” accepts the concrete TASK-028 proposal and the offered
explicit deferral of unconfirmed labeling resources. Freeze 48 attempts, 80/110/140
BPM, two documented timbres per role, seeds 42/43, 10-second requests and the
fixed-policy reporting/uncertainty rules. Record byte hashes in the freeze receipt.
Require a TASK-035/037 resource addendum before acquisition; unavailable annotation
means unresolved fields, null validation receipts and pending validation, never
substitute prompt/prediction labels. This releases TASK-029 contract work while
preserving independent-evidence requirements for M5/M6. See the
[owning protocol](evaluation/generated-audio-protocol-v1.md). Earlier draft gates
above are superseded by this acceptance and explicit deferral.

## RM-003 integration branch — 2026-11-09

At the user’s request, preserve the redesigned roadmap base at `3a6f519` on
main and integrate subsequent RM-003 work into `roadmap/rm-003-generated-audio`.
Task PRs target this branch; final integration uses a separate PR into main.
PR #74 was retargeted and merged there with user authorization.

## Generated dataset contract boundary — 2026-11-09

Adopt standalone `musa.generated` inventory v1 with synthetic source identity and
hash-bound evidence; reuse existing field domains, measurement provenance and
prediction components. Preserve production FSLD contracts because they require
FSLD IDs and non-null roles. Independent labels require annotation-backed review;
unknown/multiple/disputed fields stay explicit and history is retained.
[Specification](datasets/generated-contracts-v1.md), [evidence](experiments/2026-11-09-generated-contracts.md).

## Preserve both generated contract APIs — 2026-11-09

Resolve PR #76 against merged PR #75 by retaining the record-bundle models and
public exports in `musa.generated.models`, with inventory models isolated in
`musa.generated.inventory_models`. Inventory helpers use only inventory models;
shared plan validation and frozen inputs remain unchanged. The
[record-bundle design](design/generated-contracts-v1.md) and
[inventory specification](datasets/generated-contracts-v1.md) describe distinct
formats; neither format is silently converted to the other.

## TASK-030 generator selection — 2026-11-09

The user-selected plan adopts `stabilityai/stable-audio-3-medium`, isolated Python
3.12, one A6000, eight steps, batch one, explicit plan seeds and ten-second requests.
[Design](design/audio-generation-v1.md) owns pinned source/checkpoint/runtime and
reproduction. Preserve upstream returned PCM as FLOAT WAV with no added processing.
Use immutable objects and atomic manifest publication; interrupted running attempts
become terminal uncertainty rather than automatic retries. Missing checkpoint access
is a blocker; no model substitution or completion claim. Diagnostic smoke is separate
from TASK-032 collection; independent labels and receipts remain unresolved.


## Generated analysis transition policy — 2026-11-09

Freeze [label transitions v1](design/generated-analysis-v1.md): acoustic successes
remain measurements, experimental abstentions and unsupported fields unresolved,
and independently supported labels require matching known observations plus an
accepted review. Processing preserves independent labels; deterministic immutable
records and consecutive versions preserve prior evidence without replay churn.
Resource addenda remain mandatory before acquisition. [Verification](experiments/2026-11-09-generated-analysis.md)
binds the policy checksum and tests; no classifier threshold or silver promotion.

## TASK-035 blinded response boundary — 2026-11-09

Prepare a census of every usable generated original with opaque randomized IDs and
keep source mapping, requests, model details and the seed in owner-only analysis
artifacts. Encode each role's presence explicitly as present, absent or unknown so
unselected does not imply absent. Response conversion creates observations only;
accepted review remains a separate explicit act. Require a completed approved
resource addendum before conversion and preserve original response files/checksums.
[Design](design/generated-listening-v1.md), [verification](experiments/2026-11-09-listening-preparation.md).

## Automatic assessment amendment — 2026-11-09

Adopt the user-selected #70 plan: reuse existing automatic evidence to establish
pipeline integrity and coverage, preserving the frozen protocol/receipt and original
collection. Independent resources are unnecessary under amended M5/M6 scope. Keep
measurements, experimental scores and unresolved states distinct; never treat
requested BPM as reference truth. [Amendment](evaluation/generated-automatic-assessment-v1.md)
owns acceptance; [experiment](experiments/2026-11-09-generated-assessment.md) owns evidence.

## Prompt-derived dataset labels and automatic coherence — 2026-11-09

Repurpose RM-003 at the user’s request: requested role/BPM/timbre/duration are
dataset labels with prompt-derived provenance. Check generated audio against them
using existing duration, estimated BPM and CLAP scores. Preserve existing classifier
abstention and measurement labels; export request labels and coherence separately.
Reason: the intended deliverable is a generator of labeled data with consistency
evidence, beyond TASK-037’s integrity audit. TASK-038 owns remaining implementation
and policy choices; TASK-034 release now depends on it. Keep unchecked timbre,
unrequested key and unassessed independent accuracy explicit. Numerical tolerances
remain TODO; no coherence result or threshold is adopted by planning. See the
[owning roadmap](roadmaps/RM-003-synthetic-audio-benchmark.md).

## Remove optional research from the active RM-003 path — 2026-11-09

At the user's request, keep TASK-035 and independent annotation/review work as
preserved optional research. Accuracy/calibration, classifier-label promotion and
key estimation are outside completion scope; acoustic descriptors are optional.
Reuse completed integrity checks rather than building another audit system.
[TASK-038/#82](tasks/TASK-038-prompt-coherence.md) owns implementing the simplified
flow and investigating timbre coherence with the existing encoder. Preserve code,
contracts and frozen evidence; no timbre checker or new result is adopted here.

## Descriptive prompt coherence policy — 2026-11-09

Adopt TASK-038's user-selected descriptive reporting: signed/absolute/relative
errors against duration/BPM intent, separate half/double-tempo targets, exact ties,
competition ranks and requested-score margins. No unvalidated thresholds or overall
musical-quality pass. Freeze two timbre descriptions per requested role with
identical role wording before inference, reusing the pinned CPU CLAP encoder.
Requests remain dataset labels; original abstentions, null receipts and label
histories remain unchanged. Optional diagnostics and independent research do not
gate reporting. [Design](design/prompt-coherence-v1.md) owns semantics;
[experiment](experiments/2026-11-09-prompt-coherence.md) owns measured evidence.

## Expanded generated release — 2026-11-09

Adopt the user-selected #64 plan: preserve original A/42–43 and add A/44–45
and B/42–45 for 192 attempts. Freeze alternative wording before generation;
keep generator/runtime unchanged. Compare phrasing within matched musical
conditions and seeds descriptively, without thresholds or independent accuracy
claims. Release locally only; retain failures and all unresolved histories.

## Close generation roadmap and remove TASK-039 — 2026-11-10

Complete RM-003 at M1–M6 and integrate its verified implementation into main. Cancel TASK-039/M7 at the user’s explicit request; preserve its permanent ID. Plan automatic-only evaluation in a new roadmap, preserving original release evidence and distinguishing reference accuracy from model agreement.

## One instrument target per generated sample — 2026-11-18

Use `An audio sample featuring a single instrument: {instrument}.` in
[RM-005](roadmaps/RM-005-single-instrument-generated-retrieval.md). A single
target aligns generation and retrieval on instrument identity. Record prompt
intent and automatic assessment separately to preserve relevance provenance.

## RM-005 pilot and assessor eligibility — 2026-11-18

The user approved the [frozen protocol](evaluation/single-instrument-protocol-v1.md)
in PR #108. The approved inputs balance targets by seed and keep development
seeds disjoint from held-out seeds. The reference eligibility gate leaves all
four assessor classes unsupported because the available evidence does not
cover the exact instrument identities with qualified disjoint controls. Use
prompt-target relevance and retain unjudged assessor results in retrieval reports.

## RM-005 retrieval comparison — 2026-11-18

Keep the pilot and its reference orders frozen. The follow-up uses full
average precision to measure ordering beyond the top five, where CLAP had
already reached the precision ceiling for three classes. Pair comparisons by
query ID and keep PANNs' fixed AudioSet mapping distinct from free-text
retrieval. Prompt intent remains the only relevance reference. The
[experiment record](experiments/2026-11-18-rm005-retrieval-alternatives.md)
owns methods, model pins and measured evidence.

## Expand RM-005 with matched seed counts — 2026-11-18

Double the held-out set with 16 new seeds per target while inheriting the
original audio and development split. Preserve top-five reporting and add
recall@16 and recall@32 because there are now 32 prompt targets per query.
The [expanded experiment](experiments/2026-11-18-rm005-expanded-retrieval.md)
owns the protocol and measured evidence.

## RM-006 prospective freeze — 2026-11-19

Run the three task reviews against `dev/rm-006-instrument-effect-retrieval`.
Freeze the crossed prompts, three phrasings per crossed label and one control
per instrument before generation. Retain the pinned RM-005 models and set a
one-GPU, eight-GiB corpus budget using the previous run's throughput and WAV
sizes. The [protocol](evaluation/instrument-effect-protocol-v1.md) owns the
limits, scoring and stop rules. Prompt intent supplies the only reference.

## RM-007 prospective freeze and CPU DSP stack — 2026-11-21

Adopt deterministic CPU synthesis using pinned `numpy==1.26.4`, `scipy==1.17.1`,
and `soundfile==0.13.1` ([synth.lock](../requirements/rm007/synth.lock)) at
`48 kHz` mono `FLOAT` WAV (`channels=1`) for [RM-007](roadmaps/RM-007-controlled-synthetic-retrieval.md).
Rationale: pure CPU DSP guarantees dry-first stem derivation with exact fixed
frame counts across all five effect variants, avoids stereo-to-mono phase
cancellation when CLAP/MuQ-MuLan/CLaMP 3 downmix audio, and keeps every
synthesis and effect parameter serializable in JSON recipes. Freeze 25 dry
profiles with exact integer two-bar loop tempos (`96`, `120`, `128`, `144` BPM)
and `2.5 s` one-shots, 125 bijective canonical English prompts, development
seed `300`, held-out seeds `301`/`302`, and inherited RM-005/RM-006 model pins
in [controlled-synthetic-protocol-v1.md](evaluation/controlled-synthetic-protocol-v1.md)
before rendering (`TASK-057`). Perceived realism remains unmeasured.

## RM-008 draft planning and existing-vs-custom REAPER MCP framing — 2026-11-20

Register draft [RM-008](roadmaps/RM-008-reaper-mcp-integration.md)
([Tracker #126](https://github.com/valeesGB/MUSA/issues/126)) and
`TASK-059`–`TASK-062` (Issues #127–#130), keeping `TASK-056`–`TASK-058` on
[RM-007](roadmaps/RM-007-controlled-synthetic-retrieval.md). Record
the upfront trade-offs of reusing an existing Lua-bridge REAPER MCP server
versus building a custom bridge: propose reusing an audited upstream Lua-bridge
server paired with a minimal read-only MUSA retrieval MCP wrapper to keep BSc
thesis scope focused, while excluding `reapy`-based and OSC-only designs and
gating final selection on `TASK-059`'s macOS REAPER feasibility audit. Planning
only; no upstream server or implementation is adopted yet.

## TASK-059 freeze upstream REAPER MCP selection — 2026-11-21

Adopt Option A (upstream reuse) and freeze `xDarkzx/Reaper-MCP` `v0.8.3`
(Apache-2.0, commit `525b62cab7b31f57920bd904f4c4b85627ff0aa2`) with an 18-tool
`musa-v1` allowlist profile (`REAPER_MCP_PROFILE_FILE`), paired with a read-only
`musa-mcp` retrieval wrapper (`TASK-060`). Rationale: live macOS Apple Silicon
REAPER 7.84 sandbox checks verified clean `uv` install without `reapy`,
prompt-free targeted WAV insertion (`PCM_Source_CreateFromFile` +
`AddMediaItemToTrack`), pitch-preserving BPM playrate stretching (`D_PLAYRATE`,
`B_PPITCH=1`, `D_LENGTH = len / rate`), undo reversal, and native exact tool
filtering (174 -> 18 tools; `project_new` is excluded because REAPER action
`40023` blocks the Lua bridge with a modal save prompt on unsaved projects,
along with redundant `project_undo_group`, `item_insert_media`, and
`track_create`). Rejected `TwelveTake-Studios/reaper-mcp` (`3718e015`:
uses `InsertMedia`, lacks per-item playrate/`B_PPITCH` and tool filtering) and
`shiehn/total-reaper-mcp` (`5e87d523`: lacks `D_PLAYRATE`/`B_PPITCH`, unbounded
`mcp>=1.1.2`, committed `.venv`), and excluded `reapy` (`bonfire-systems/reaper-mcp`)
and OSC-only (`sandraschi/reaper-mcp`) architectures. Custom Lua-bridge fallback
is not triggered. [Design](design/reaper-mcp-integration-v1.md) owns the frozen
contract; [audit record](experiments/2026-11-21-reaper-mcp-audit.md) owns
measured observations. As future post-thesis work beyond RM-008, MUSA plans to
replace the upstream REAPER MCP with a custom REAPER MCP server built from
scratch to remedy the observed upstream limitations (single-block atomic batch
undo, non-blocking new project tabs, native `B_LOOPSRC` loop toggling, and a
compact native tool surface without external allowlist/supersede workarounds).

## RM-009 draft planning: LLM query planner and lightweight composition engine — 2026-11-22

Register draft [RM-009](roadmaps/RM-009-query-planner-and-composition-engine.md)
([Tracker #141](https://github.com/valeesGB/MUSA/issues/141)) and `TASK-064`–`TASK-068`
(Issues #142–#146) to connect single natural-language user prompts into `RM-008`'s
verified `musa_retrieve` -> `src/musa/mcp/arrangement.py` -> REAPER `load_loops` handoff.
User-confirmed architectural boundaries:
- **Provider-agnostic HTTP planner (`src/musa/planner/`):** Use standard OpenAI-compatible
  `/chat/completions` over existing `requests` + Pydantic v2 structured JSON (plus an
  offline `MockPlannerBackend`), avoiding heavyweight provider-specific SDK dependencies
  and keeping API keys strictly in environment variables.
- **Lightweight deterministic composition (`src/musa/composition/`):** Limit deterministic
  arrangement logic to playrate-distortion-aware candidate selection (`playrate_aware` /
  `top1`), multi-section bar-grid scheduling (`position_sec`, `item_duplicate`,
  `item_set_length`), and default per-role mix levels with planner overrides; explicitly
  defer chroma harmonic and LFER/centroid cross-track scoring so the engine stays
  descriptor-optional.
- **Dual surface:** Expose both `musa-compose` CLI (one-shot, `--dry-run`, and
  `--interactive` listen-and-revise) and a read-only `musa_compose_plan` tool in
  `musa-mcp` while preserving frozen `RM-001` retrieval semantics and `RM-008`'s 18-tool
  `musa-v1` REAPER profile.
Planning only; schemas and formulas freeze in `TASK-064` and no implementation is adopted yet.
