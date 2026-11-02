# Decision log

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
