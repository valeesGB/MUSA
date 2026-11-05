# Decisions by topic

## State

Current summary of recorded choices, updated 2026-11-05. The complete
[dated log](archive/2026-11-05-decisions-log.md) is retained; its older statements
are historical where later choices supersede them. Proposed model/extraction/
ranking settings remain in design and RM-001, not confirmed implementation facts.

## Project and memory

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

## Retrieval scope and evaluation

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
  owns detailed planning and remains a draft.

## Data and provenance

- Use FSLD first; secondary datasets remain deferred. The historical 200–500
  starter range is now a 400-loop proxy followed by the full library.
  [Original selection](archive/2026-11-05-decisions-log.md#2026-11-04--multimodal-rag-evaluation-metrics-and-dataset-selection).
- Keep proxy/full audio trees separate, sharing annotations and metadata, to
  support both prototyping and full-library evaluation without path collisions.
  Use resumable full downloads and selective HTTP Range proxy ingestion.
  [Dual data layout](archive/2026-11-05-decisions-log.md#2026-11-05--dual-dataset-architecture-proxy-and-full-dataset-separation)
  and [selective ingestion](archive/2026-11-05-decisions-log.md#2026-11-05--data-engineering-architecture-and-http-range-selective-proxy-ingestion).
- Older claims of ground-truth coverage/consensus and 9,455 loops are unresolved,
  not adopted facts. The [download run](experiments/2026-11-05-fsld-download.md)
  recorded 9,486 WAV files and integrity checks; [TASK-001](tasks/TASK-001-catalog-audit.md)
  still owns count reconciliation, label provenance and evaluation eligibility.
  See [dataset specification](datasets/fsld.md).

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
