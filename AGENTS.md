# Agent instructions

## Start here

- Read `README.md`, `docs/context.md`, and `docs/status.md` before making changes.
- Read `docs/decisions.md` for established choices and any relevant literature or experiment notes.
- Use the `fff` MCP server by default for file discovery and text search. Use `rg` only when `fff` is unavailable or cannot perform the needed search.

## Repository boundaries

- `src/`: implementation and reusable research code.
- `tests/`: checks for implementation behavior.
- `scripts/`: repeatable build, analysis, and figure-generation commands.
- `thesis/`: editable LaTeX manuscript, references, figures, and tables.
- `docs/`: persistent project memory, including context, decisions, progress, and research notes.
- `thesis/build/`: generated output; do not edit or commit it.

## Working conventions

- Keep changes focused on the requested work. Do not choose a research topic, programming stack, or university format without supporting context.
- Mark missing information with `TODO`; never invent citations, experimental results, measurements, or institutional requirements.
- Keep research claims traceable to a verified reference or a documented experiment. Record uncertainty explicitly.
- Keep manuscript edits in the relevant chapter; keep `thesis/main.tex` focused on document assembly.
- Generate figures and tables reproducibly when possible. Record the command, inputs, and relevant parameters with experiment notes.
- Never put credentials, private participant information, or large datasets in the repository.
- Run checks appropriate to the change. After LaTeX edits, run `make thesis`; report if tooling prevents verification.

## Maintain memory

- Update `docs/status.md` after meaningful work: current state, completed work, next actions, and blockers.
- Record durable choices and their reasons in `docs/decisions.md`.
- Update `docs/context.md` when the research scope or confirmed requirements change.
- Store source summaries in `docs/literature/` and reproducibility notes in `docs/experiments/`.
- Keep memory concise and factual. Distinguish confirmed facts, proposals, and open questions; link to files instead of duplicating their contents.
