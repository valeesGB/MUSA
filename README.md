# Bachelor's thesis

A workspace for research code, an agent-editable LaTeX manuscript, and persistent project memory.

```text
.
├── AGENTS.md          # Instructions for coding agents
├── src/               # Research implementation
├── tests/             # Implementation checks
├── scripts/           # Repeatable commands and figure generation
├── thesis/
│   ├── main.tex       # Manuscript entry point
│   ├── metadata.tex   # Title, author, institution, supervisor, date
│   ├── chapters/      # One editable file per chapter
│   ├── references.bib # Verified bibliography entries
│   ├── figures/       # Manuscript figures
│   ├── tables/        # Reusable LaTeX tables
│   └── build/         # Generated PDF and auxiliary files (ignored)
├── docs/
│   ├── context.md     # Scope, requirements, and open questions
│   ├── status.md      # Current state and next actions
│   ├── decisions.md   # Durable decisions and rationale
│   ├── literature/   # Source summaries
│   └── experiments/  # Methods, commands, and results
└── .vscode/           # Extension recommendation and build settings
```

## Write and preview

Open this folder in VS Code and install the recommended LaTeX Workshop extension.
A TeX distribution providing `pdflatex` and `latexmk` must be available on your PATH
(for example, MacTeX or TeX Live).

Edit `thesis/metadata.tex` and the files under `thesis/chapters/`. Open
`thesis/main.tex`, run **LaTeX Workshop: Build LaTeX project**, then
**LaTeX Workshop: View LaTeX PDF file**. The workspace configures PDF output in
`thesis/build/` and rebuilds when source files change, including agent edits.
See the [LaTeX Workshop build documentation](https://github.com/James-Yu/LaTeX-Workshop/wiki/Compile).

From a terminal at the repository root:

```sh
make thesis  # Produce thesis/build/main.pdf
make clean   # Remove LaTeX build products
```

Add verified BibTeX entries to `thesis/references.bib`, enable the bibliography
lines at the end of `thesis/main.tex`, and cite entries with `\cite{key}`.
The starter uses a generic report layout; adapt it to confirmed university rules.

## Research and agent workflow

Start each session with `AGENTS.md`, `docs/context.md`, and `docs/status.md`.
Put implementation in `src/`, checks in `tests/`, and repeatable commands in
`scripts/`. The programming language and dependency setup are intentionally
unspecified until the research requirements are known.

Use `docs/` as shared memory and update it when work changes the project state.
See `docs/README.md` for note templates and conventions.
