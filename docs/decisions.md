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

- **2026-11-06 — Empty pilot shortlist / no final inference:** current local and
  caption configurations fail predeclared reliability controls. Initial and fresh
  paced hosted configurations retain resource-aware pending decisions, with all
  trials and errors preserved; no exact configuration has a go receipt. Freeze an
  empty eligible shortlist and stop before TASK-021. The pilot/negative selection
  deliverable is complete; hosted reliability and roadmap/human-study completion
  remain unresolved. Any remediation must be separately versioned, developed only
  on development data and followed by a fresh full pilot. Do not tune on these
  outcomes, reset retry budgets, repair outputs or silently adopt another model.
  [Experiment and exact evidence](experiments/2026-11-06-judge-reliability-pilot.md).

- **2026-11-06 — Hosted pilot resource recovery:** retain the initial hosted
  attempt and all exhausted retry budgets. After the user's continued-work
  instruction, finish its remaining trials with pacing, then run one fresh v1.2
  configuration with a ten-second presentation floor and exact execution CLI hash.
  The pacing clock survives restart. Model/revision, prompts, decoding, controls,
  all 102 inference inputs, pool and thresholds remain unchanged. This addresses
  observed HTTP 429 availability without tuning on quality outcomes. Server
  failures remain pending under the frozen availability handling; no paid calls,
  response repair, retry-budget reset or final inference is authorized.
  [Pilot evidence and commands](experiments/2026-11-06-judge-reliability-pilot.md).

- **2026-11-06 — Exact-configuration pilot gates:** execute all protocol v1.2
  controls on the existing eligible pilot pool without changing retrieval or
  thresholds. Save raw responses, independent caption provenance and complete
  trial denominators. Repeats require distinct generations; reversed pairs retain
  the same opaque candidate identities. Final inference and final captioning must
  replay an evidence-bound go receipt for the exact config/protocol/pool/captioner.
  Missing work or unavailable resources remain pending; completed failures require
  a separately versioned remediation and fresh pilot. This prevents adapter
  formatting acceptance from being treated as reliability evidence.
  [Pilot record](experiments/2026-11-06-judge-reliability-pilot.md).

- **2026-11-06 — Complete hosted acceptance with explicit v1.2 replacement:**
  user authorized proceeding with the completion plan. Select Gemini 3.5
  Flash-Lite/minimal explicitly, bound to the same project's original disabled-
  billing attestation through separate private model-specific evidence. Preserve
  3.8 failures and v1/v1.1. Exclude Music Flamingo from the current shortlist and
  Audio Flamingo from pairwise/full pilot use because recorded native format/input
  limitations remain unresolved. This completes adapter acceptance, not judge
  reliability; require a fresh TASK-020 pilot. [Amendment](evaluation/judge-protocol-v1.2.md)
  and [real acceptance](experiments/2026-11-06-hosted-judge-v1.2.md).

- **2026-11-06 — Isolate Flamingo development candidates:** test pinned Music
  Flamingo 2601 before Audio Flamingo 3 using a separate locked native runtime
  and `flamingo-development-v1` configuration. Retain v1.1 prompts/grammar and
  frozen bundles; use an explicit LMFE core bridge because its upstream
  Transformers integration imports a removed v4 symbol. Preserve failed attempts,
  rather than changing output budgets or composing pairwise preferences from
  separate pointwise scores. Neither candidate is adopted; new input/format
  remediation needs explicit versioning, and TASK-020 still owns reliability.
  [Design/source review](design/judge-flamingo-development-v1.md),
  [measured evidence](experiments/2026-11-06-flamingo-development.md).

- **2026-11-06 — Version structured judgment decoding:** after v1 development
  format failures, adopt generation-time constraints as a separate v1.1 amendment.
  Preserve raw failures and the original frozen bundle; do not repair responses.
  Bind new decoding/dependency/source identities into caches. Grammar controls
  syntax/capabilities; the model still chooses scores, evidence and abstention.
  This resolves local format checks, not reliability. Require a fresh pilot.
  [Amendment](evaluation/judge-protocol-v1.1.md) and
  [measured development checks](experiments/2026-11-06-structured-judge-smoke.md).


- **2026-11-06 — Freeze RM-002 protocol v1:** use source-motivated Qwen2-Audio and independent Qwen captions/Qwen2.5 text candidates for a pilot, with Gemini conditional on free-only access. Freeze five development, five pilot and fifteen final queries, byte-hash ownership quarantine, anchored rubrics and all control denominators before inference. Reused audio stays in private retrieval maps but is withheld from later split judgments. This prevents score leakage while exposing coverage loss. No final configuration is adopted until every applicable pilot gate passes. [Protocol](evaluation/judge-protocol-v1.md) owns exact rules.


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

- **2026-11-06 — Native open-model development:** pin Qwen3 native reasoning and
  MOSS official GitHub inference classes in separate v1.3/v1.4 profiles and locks;
  hash-check MOSS custom source before import, without patching upstream code.
  Preserve complete raw outputs and strict metadata/schema checks. Failed native
  formatting is not repaired or treated as a musical-quality result; timeouts and
  unavailable access do not establish reliability no-go. FIGMA cosine retrieval
  needs separate calibration; do not substitute it for the frozen anchored judge.
  Retain all development failures, require versioned remediation and fresh
  development acceptance before a complete unchanged-threshold pilot.
  [Audit](evaluation/judge-open-candidates-v2.md), [observations](experiments/2026-11-06-open-audio-judges.md).

- **2026-11-06 — MOSS format remediation:** user authorized making MOSS work.
  V1.5 uses the existing strict generation grammar rather than repairing v1.4
  outputs, preserves the old lock/profile/evidence, and adds a separately locked
  format dependency set. Require native single/pair development acceptance and
  then all unchanged pilot controls. Resource-unavailable local runs remain
  pending, consistent with the existing resource-aware hosted policy.
  [Protocol](evaluation/judge-protocol-v1.5.md).

- **2026-11-06 — Keep MOSS format acceptance separate from reliability:** retain
  the exact v1.5 no-go after schema remediation, with no threshold relaxation or
  prompt/score tuning on pilot outcomes. Future quality changes require another
  versioned development profile and fresh complete pilot. Working structured
  generation is insufficient to authorize final relevance inference.
  [Measured evidence](experiments/2026-11-06-moss-structured-judge.md).

- **2026-11-06 — Qwen first, then simplify:** the user specifies this order for
  TASK-024. Test native non-thinking Qwen3-Omni Instruct with the existing rubric
  and generation grammar before implementing a new semantic-only contract. Keep
  previous no-go outcomes immutable; the new task cannot inherit a final go from
  schema compliance or from reinterpreted old scores.
  [Task](tasks/TASK-024-qwen-simple-judges.md), [v1.6](evaluation/judge-protocol-v1.6.md).

- **2026-11-07 — Separate simpler relevance target:** after completing Qwen's
  unchanged-task test, use a direct single-audio categorical semantic contract.
  Keep metadata outside the prompt and retain explicit insufficient evidence;
  never map old scores or relabel old no-go evidence. Cross tone/pulse descriptions
  across both matching and mismatching audio so constant/query-only predictions
  cannot pass grounding checks. Constructed physical labels establish only
  diagnostic behavior; real-loop musical semantic validity remains unvalidated.
  [Frozen specification](evaluation/simple-relevance-v2.md).

- **2026-11-07 — Preserve simpler diagnostic failures:** retain v2.0 outcomes
  without tuning or silently adding a silence filter. Stable categories and
  constructed grounding do not validate natural music relevance. A proposed
  deterministic digital-silence precheck is a future versioned pipeline change,
  not a retroactive model success. [Evidence](experiments/2026-11-07-simple-relevance.md).

- **2026-11-07 — Default simpler MOSS and two-GPU benchmark:** user explicitly
  selects the simpler task and confirms A/B/D preference should come from MOSS.
  Use two full replicas (the model fits one GPU) for throughput. Freeze device
  identities, scheduling and cross-GPU duplicate controls. Compare strong-match
  yield across fixed top-five slots, then partial-match yield; preserve ties and
  unassessed/excluded coverage. Keep final data quarantined and earlier failures
  intact: this is exploratory operational use, not reliability/human validation.
  [TASK-025](tasks/TASK-025-moss-default-benchmark.md).

## Semantic preference does not select retrieval defaults — 2026-11-07

The [TASK-025 benchmark](experiments/2026-11-07-moss-default-benchmark.md)
reports MOSS's frozen semantic-label preference. Keep retrieval defaults and
exact BPM/key evaluation unchanged: this small non-final comparison has unequal
eligible coverage and no human ground truth. Operational evaluator selection
does not reverse earlier diagnostic failures or authorize final inference.

## Standalone FIGMA comparison — 2026-11-07

User selects FIGMA as a full-library retrieval engine. Freeze official raw-text
and audio settings before outcomes; compare top-five slots for the existing ten
non-final queries using simpler MOSS. Use a new comparison artifact and union
split ownership across A/B/D/FIGMA. Fresh labels for all eligible units avoid
assuming old runtime/cache equivalence after extending the implementation;
original evidence remains unchanged. The [protocol](evaluation/figma-retrieval-v1.md)
owns settings and metrics. This does not select retrieval defaults or lift final gates.
