# Decision log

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
