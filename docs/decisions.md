# Decision log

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
