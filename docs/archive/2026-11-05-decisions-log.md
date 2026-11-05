# Decision log

## State

Historical decision log, retained with only local Markdown destinations rebased.
Use the [topic summary](../decisions.md) for current choices and supersession.
The two-page abstract limit, amber thesis-focus legend, earlier logo layouts,
consolidated manuscript convention and broader evaluation workflow have later
replacements. Counts, annotation claims, institutional assertions and build/page
reports below are historical reports, not newly verified facts.

## Updated

2026-11-05 (archived).

## Related records

[Archive index](index.md) and [migration record](../experiments/2026-11-05-docs-reorganization.md).

## Original log

## 2026-11-05 — Structured roadmap and task memory

- Decision: maintain permanent sequential `RM-NNN` and `TASK-NNN` records,
  registries, and templates in `docs/`. Read the roadmap registry at startup and
  follow linked task records before continuing work. Update records, registry
  rows, and project status after meaningful progress; retain completed and
  superseded records. See [memory conventions](../README.md).
- Reason: the user requested structured storage and retrieval for this roadmap
  and all future roadmaps/tasks, preserving continuity across sessions.
- Consequence: [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) is saved as
  `draft`; [TASK-001](../tasks/TASK-001-catalog-audit.md) is `todo`. Saving the plan
  does not establish its proposed technical settings as implemented behavior.

## 2026-11-05 — First retrieval deliverable and evaluation scope

- Decision: first deliver a reusable retrieval engine and CLI, English-only
  text queries plus explicit constraints, incrementally toward evaluation.
  Use external GPU resources for offline extraction and automatic evaluation only.
- Reason: explicit user choices during roadmap drafting.
- Consequence: defer LLM interpretation, reference-audio input, composition,
  and REAPER integration. Do not claim stylistic NDCG or semantic Recall@k
  without independent judgments; earlier predictions are hypotheses, not results.
  This narrows the initial evaluation scope from the 2026-11-04 proposal.

## 2026-11-05 — Dual dataset architecture: proxy and full dataset separation

- Decision: restructure `data/raw/fsld/` into explicit `proxy/` and `full/` subdirectories, while sharing common annotations (`annotations/`) and master metadata (`metadata.json`). Move the 400 proxy loops to `data/raw/fsld/proxy/audio/` and point `fsld_proxy_catalog.parquet` / `.csv` to this location. Build `scripts/download_full_dataset.py` with `download_file_resumable` to stream `FSL10K.zip` (8.84 GB) into `data/raw/fsld/full/` with HTTP Range resumption. Pre-generate the master full catalog (`fsld_full_catalog.parquet` and `.csv`, 9,486 rows) from cached metadata.
- Reason: allows researchers to seamlessly switch between the lightweight 400-loop proxy dataset (for rapid testing, feature extraction verification, and CI) and the full 9,486-loop dataset (for large-scale benchmarking and final thesis evaluation) without path collisions or data duplication. Resumable downloads protect against network timeouts on the 8.84 GB payload.
- Consequence: both catalogs co-exist in `data/processed/`. Download of the full 8.84 GB archive runs in the background with automatic resumption if interrupted.


## 2026-11-05 — Acknowledgments chapter with Minecraft font and Julian Gough's End Poem

- Decision: write the thesis acknowledgments in `thesis/chapters/00-acknowledgments.tex` using the text of Julian Gough's *End Poem* from Minecraft (dedicated by the author to the public domain, CC0) rendered in the authentic bitmap pixel font (`Minecraft.ttf` from dafont). Include it in `thesis/main.tex` in `\frontmatter` under the heading `Ringraziamenti`.
- Reason: user requested writing the acknowledgments with the dafont Minecraft font and Julian Gough's End Poem in a separated TeX file in chapters.
- Implementation:
  - Downloaded `Minecraft.ttf` from dafont to `thesis/fonts/`.
  - Generated `minecraft.enc`, `Minecraft.afm`, and `minecraft.tfm` using `fonttools` and TeX Live `afm2tfm`, along with `t1minecraft.fd` and dual-engine setup in `thesis/main.tex` (`pdfmapline` for pdfTeX, `fontspec` fallback for XeTeX/LuaTeX).
  - Formatted the dialogue into the iconic centered layout with two distinct, print-friendly voice colors: Dark Aqua (`#007575`) for Speaker 1 and Dark Green (`#1A752C`) for Speaker 2.
  - Parameterized the player name as `Valees_` with `\catcode`\_=12` in the chapter scope to support literal underscores without math-mode conflict, and preserved glitched thought tokens (`***§§§???`, `**??§§`).
  - Added TeX Live binary path export to `Makefile` for standalone build reliability.
- Consequence: `make thesis` compiles cleanly to `thesis/build/main.pdf` (32 pages), incorporating the acknowledgments spanning pages ii–vii in frontmatter, indexed in `Indice`.

## 2026-11-05 — Data engineering architecture and HTTP Range selective proxy ingestion

- Decision: implement a dedicated data engineering pipeline in `src/musa/` backed by `ZenodoClient`, using HTTP Range requests to remotely inspect the central directory of Zenodo archive `FSL10K.zip` (8.84 GB) and extract only the target 400 proxy loops (`data/raw/fsld/audio/`) and `metadata.json`, coupled with consensus parsing of `annotations.zip`. Generate the local catalog conforming strictly to Section 4 of `docs/experiments/datasets.md` exported to `data/processed/fsld_proxy_catalog.parquet` and `.csv`.
- Reason: downloading the entire 8.84 GB archive would consume excessive bandwidth, local disk space, and time for prototyping. Selective HTTP Range requests download only ~430 MB of exact, verified `.wav` audio files in seconds. Stratified deterministic sampling guarantees exactly 100 loops per musical role (`bass`, `drums`, `keys`, `lead`) with verified non-discarded, well-cut, and tempo-annotated properties.
- Consequence: clean, reproducible local catalog with 400 samples ready for offline acoustic feature extraction (`librosa`) and vector indexing (`CLAP`). All raw audio and binary catalogs are ignored in `.gitignore` to prevent repository bloat.


## 2026-11-05 — Tightened vertical spacing between logo and title

- Decision: enclose `\includegraphics` for the MUSA logo inside the local `\singlespacing` title block and tighten vertical distance with `\\[-0.15cm]` in `thesis/main.tex`.
- Reason: user requested reducing the gap between the logo and the title; previously the logo was subject to double spacing, creating a 94px disconnect.
- Consequence: vertical distance between logo and title reduced from 94px to 27px, matching the cohesive 19px interline spacing of the title. Compiled `thesis/build/main.pdf` (26 pages).

## 2026-11-05 — Refined title interline spacing and MUSA logo scale

- Decision: adjust MUSA logo scale on frontispiece to `height=3.0em` and tighten title line spacing by overriding global double spacing with local `\singlespacing` and `\fontsize{26}{30}\selectfont` in `thesis/main.tex`.
- Reason: user feedback identified `4.8em` as oversized and requested tighter row spacing between "Multimodal Understanding" and "and Sound Arrangement".
- Consequence: reduced row gap from 68px to 19px, achieving a cohesive, compact title block under a well-proportioned logo; cleanly compiled `thesis/build/main.pdf` (26 pages).

## 2026-11-05 — Logo placement above title without punctuation

- Decision: enlarge the vector MUSA logo (`height=4.8em`) and place it directly above the title text on the frontispiece (`thesis/main.tex`), removing any colon or semicolon separator. The title is set in two lines (`Multimodal Understanding` / `and Sound Arrangement`) at 26pt bold.
- Reason: user requested a larger, standalone logo placed over the title rather than an inline lockup with punctuation, yielding better branding impact and visual balance.
- Consequence: clean vertical layout aligned with the document's left margin; recompiled `thesis/build/main.pdf` (26 pages).

## 2026-11-05 — Frontispiece typography hierarchy and official metadata

- Decision: standardize frontispiece typography in `thesis/main.tex` into a 3-tier hierarchy:
  1. Title: 26pt bold with inline vector MUSA logo, cleanly wrapping into two left-aligned lines.
  2. Subject and academic names: 17pt bold (`Elementi di Intelligenza Artificiale`, `Prof. Giancarlo Sperlì`, `Valerio Lisita`).
  3. Administrative labels: 14pt regular (`Elaborato finale in`, `Relatore:`, `Candidato:`, `matr. N46006910`, `Anno Accademico 2025/2026`).
  Remove `chapters/00-abstract.tex` from document assembly.
- Reason: replaces the compressed `\resizebox` lockup which caused the title to appear smaller than course/candidate names, ensuring visual dominance for the thesis title and adhering to Federico II frontispiece standards.
- Consequence: clean 26-page compilation for `thesis/build/main.pdf`; preserved `chapters/00-abstract.tex` as a standalone asset.

## 2026-11-05 — Title page and header styling with MUSA logo lockup

- Decision: adopt a paper-style title lockup on the thesis frontispiece
  (`thesis/main.tex`) and abstract header (`thesis/chapters/00-abstract.tex`)
  featuring exclusively `assets/musa-logo.svg : Multimodal Understanding and Sound Arrangement`
  on a single line, exactly mirroring the OLMo paper format requested by the user.
- Reason: visual consistency, minimalism, and professional branding for the project.
- Consequence: removed multi-line Italian subtitles from the main title block,
  leaving the clean acronym expansion next to the vector logo. Updated
  `thesis/build/main.pdf` and refreshed artifact previews.

## 2026-11-04 — Thesis structure and 40-page budget allocation

- Decision: adopt a 5-chapter thesis structure outlined in
  `docs/thesis-outline.md`, targeting ~40 pages of main matter with exactly
  10 pages allocated to Chapter 4 (Experimental Evaluation and Results).
- Reason: aligns with Bachelor's thesis standards in Computer Engineering
  (Federico II) and satisfies the user requirement of a 40-page manuscript
  featuring a thorough 10-page experimental evaluation.
- Consequence: chapters are budgeted as: Ch1 Introduction (4p), Ch2 Background
  and SOTA (7p), Ch3 Architecture and Methodology (11p), Ch4 Evaluation and
  Results (10p), Ch5 Conclusions (3p).

## 2026-11-04 — Multimodal RAG evaluation metrics and dataset selection

- Decision: adopt Freesound Loop Dataset (FSLD) as the primary and immediate
  starter dataset for prototyping MUSA, starting with an initial subset of
  200–500 loops, as detailed in `docs/experiments/datasets.md`. Secondary
  datasets (MedleyDB, MusicCaps, SDD) are deferred as optional extensions.
  Scope the active quantitative evaluation in `docs/experiments/retrieval-metrics.md`
  to technical/librosa constraints (TCR_BPM, HCR, ATC_bass) and semantic IR
  metrics (role P@k, Recall@k, NDCG@5, latency). Move ensemble arrangement
  coherence to future extensions, and formalize the ablation study protocol in
  a standalone document (`docs/experiments/ablation-study.md`).
- Reason: FSLD provides production-ready loops with pre-annotated BPM, key,
  and instrument roles without requiring manual audio slicing or complex
  permissions, enabling rapid local prototyping in minutes.
- Consequence: experimental memory is clearly modularized between baseline
  metrics and comparative architectural ablations (CLAP-only, filter-only,
  standard text-audio, and full MUSA hybrid).

## 2026-11-02 — Project name

- Decision: use MUSA, expanded as “Multimodal Understanding and Sound
  Arrangement”, with the subtitle “Agente per la produzione musicale assistita
  usando RAG multimodale”.
- Reason: the user approved this acronym after requesting a musical name.

## 2026-11-02 — Two sections within the abstract

- Decision: add a descriptive title and separate the general introduction and
  pipeline from the indexing/retrieval explanation and its two diagrams.
- Reason: the user requested this structure and asked to remove explicit
  references to what the thesis focuses on. Remove the amber-border legend
  and corresponding caption wording; retain the visual color emphasis.
- Consequence: the abstract spans five pages; update its standalone export.

## 2026-11-02 — Expand the abstract with retrieval diagrams

- Decision: place the general pipeline and both detailed retrieval diagrams in
  the abstract; keep their explanations and descriptor table in the chapter.
- Reason: the user explicitly lifted the two-page limit and requested the
  diagrams inside the abstract. This supersedes that limit in earlier entries.
- Consequence: the abstract now spans four pages, with one figure per page
  after the opening prose. Figure definitions are not duplicated in the chapter.

## 2026-11-02 — Visual emphasis and retrieval diagrams

- Decision: use amber borders to mark the thesis focus (analysis, index and
  retrieval) in the abstract. Replace text-heavy detail diagrams with icon
  tiles and parallel retrieval branches; keep specifications in the chapter.
- Reason: the user requested clearer, more engaging visual diagrams and an
  explicit indication of what the thesis develops.
- Consequence: use shared native TikZ styling and individual SVG icons; retain
  the two-page abstract and refresh its standalone export after figure edits.

## 2026-11-02 — Detailed retrieval proposal

- Decision: add a separate retrieval chapter with an indexing diagram and a
  query/retrieval diagram, reusing individual SVG icons and native TikZ layout.
- Reason: the user requested sound characteristics, library composition and
  retrieval details; the abstract must remain within two pages.
- Status: proposed hybrid design, not implemented or evaluated. CLAP, numerical
  descriptors, lexical retrieval and fusion settings are candidates. See
  `docs/literature/multimodal-retrieval.md` for sources and open choices.

## 2026-11-02 — Two-page abstract and pipeline

- Decision: keep the abstract text on one page with local 12 pt type and 1.1
  line spacing; place the pipeline and caption on the following page.
- Reason: the user requested a maximum of two pages for this material.
- Consequence: this compact formatting is scoped to the abstract; the remaining
  manuscript retains its template formatting.

## 2026-11-02 — Pipeline with individual SVG icons

- Decision: compose the pipeline in `thesis/figures/pipeline.tex` using TikZ,
  with nine separate SVG icons in `thesis/figures/icons/`.
- Reason: the user clarified that SVG should be used for the icons, rather than
  for a single diagram. This supersedes the initial whole-diagram SVG approach;
  its source and generator have been removed.
- Build: `make figures` converts only the SVG icons to PDF using librsvg;
  `make thesis` assembles the diagram as native LaTeX graphics.
- Scope: the diagram follows the architecture proposed in the existing abstract.
  The abstract is included from `chapters/00-abstract.tex`; the other template
  content stays in `main.tex`.

## 2026-11-02 — Initial repository structure

- Decision: use `src/` for research code, `thesis/` for the manuscript, and `docs/`
  for project memory, with shared agent instructions in the root `AGENTS.md`.
- Reason: keep implementation, submitted prose, and session context easy to locate.
- Consequence: update memory notes alongside meaningful changes.

## 2026-11-02 — Initial manuscript format

- Decision: scaffold a modular LaTeX report with latexmk and VS Code LaTeX Workshop settings.
- Reason: text-based chapters are editable by agents and support PDF preview in VS Code.
- Status: provisional; replace or adapt the layout when university requirements are confirmed.
- Consequence: a TeX distribution and latexmk are required to build; generated files stay in `thesis/build/`.

## 2026-11-02 — Consolidated manuscript

- Decision: keep the active template content directly in `thesis/main.tex`, as
  requested by the user, superseding the modular manuscript convention.
- Reason: remove the separate top-level chapter and front-matter files.
- Consequence: edit manuscript sections in `main.tex`; bibliography and image
  assets remain separate, and generated `main.pdf` files are ignored.
