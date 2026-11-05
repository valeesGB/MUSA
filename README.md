# Bachelor's thesis

A workspace for research code, an agent-editable LaTeX manuscript, and persistent project memory.

```text
.
├── AGENTS.md          # Instructions for coding agents
├── assets/            # Project assets and architecture schemas
│   └── MUSA-rag-architecture.excalidraw # Excalidraw MUSA RAG architecture schema
├── src/               # Research implementation
├── tests/             # Implementation checks
├── scripts/           # Repeatable commands and figure generation
├── thesis/
│   ├── main.tex       # Title page and chapter assembly
│   ├── chapters/      # Manuscript chapter sources
│   ├── bibliography.bib # Verified bibliography entries
│   ├── figures/       # Manuscript figures
│   ├── tables/        # Reusable LaTeX tables
│   └── build/         # Generated PDF and auxiliary files (ignored)
├── docs/
│   ├── README.md      # Research knowledge-base navigation hub
│   ├── context.md     # Scope, requirements, and open questions
│   ├── status.md      # Current state and next actions
│   ├── decisions.md   # Choices by topic, linked to historical entries
│   ├── design/        # Technical proposals
│   ├── datasets/      # Data specifications and deferred alternatives
│   ├── literature/    # One summary per source
│   ├── evaluation/    # Metrics and planned comparisons
│   ├── experiments/   # Recorded commands, observations, and limits
│   ├── manuscript/    # Outline and export instructions
│   ├── roadmaps/      # Permanent roadmap registry and records
│   ├── tasks/         # Permanent task registry and acceptance evidence
│   ├── templates/     # Memory and planning templates
│   └── archive/       # Historical logs and superseded notes
└── .vscode/           # Extension recommendation and build settings
```

## Write and preview

Open this folder in VS Code and install the recommended LaTeX Workshop extension.
A TeX distribution providing `pdflatex` and `latexmk` must be available on your PATH
(for example, MacTeX or TeX Live).

Edit `thesis/main.tex` for title-page details and chapter assembly; edit manuscript content in `thesis/chapters/`. Open
`thesis/main.tex`, run **LaTeX Workshop: Build LaTeX project**, then
**LaTeX Workshop: View LaTeX PDF file**. The workspace configures PDF output in
`thesis/build/` and rebuilds when source files change, including agent edits.
See the [LaTeX Workshop build documentation](https://github.com/James-Yu/LaTeX-Workshop/wiki/Compile).

From a terminal at the repository root:

```sh
make thesis  # Produce thesis/build/main.pdf
make clean   # Remove LaTeX build products
```

Add verified sources to `thesis/bibliography.bib`
and cite entries with `\cite{key}`.
The starter uses a generic report layout; adapt it to confirmed university rules.

## Research and agent workflow

Start each session with `AGENTS.md`, `docs/context.md`, and `docs/status.md`.
Implementation lives in `src/musa/`, checks in `tests/`, and repeatable commands in
`scripts/`. The Python environment is managed via `uv` and `pyproject.toml`.

### Python environment and data ingestion

```sh
# Setup virtual environment and dependencies
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Run tests
pytest tests

# Download and index the FSLD proxy dataset (400 loops: 100/role)
python scripts/download_proxy_dataset.py --quota-per-role 100 --seed 42
```

Use `docs/` as shared memory and update it when work changes the project state.
Start at the [research knowledge base](docs/README.md) for navigation and memory
conventions. Browse [design](docs/design/index.md), [datasets](docs/datasets/index.md),
[sources](docs/literature/index.md), [evaluation](docs/evaluation/index.md),
[recorded runs](docs/experiments/index.md), and [manuscript planning](docs/manuscript/index.md).
Execution plans remain in the [roadmap](docs/roadmaps/index.md) and
[task](docs/tasks/index.md) registries.
