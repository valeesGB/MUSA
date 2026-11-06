# Agent instructions

## Start here

- Read `README.md`, `docs/context.md`, and `docs/status.md` before making changes.
- Read `docs/decisions.md` for established choices and any relevant literature or experiment notes.
- Read `docs/README.md` for memory conventions and `docs/roadmaps/index.md` for planned work; open the relevant roadmap and linked task before continuing it.
- Use `docs/README.md` as the navigation hub and follow section indexes for relevant notes. Archived logs and historical proposals are not current guidance; follow replacement links and state labels.
- Use the `fff` MCP server by default for file discovery and text search. Use `rg` only when `fff` is unavailable or cannot perform the needed search.
- Use `uv` by default for Python environment management, running scripts, and executing tests (`uv run pytest`).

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
- Use `uv` instead of standard `venv` or `pip` for Python environment and dependency management. Run tests and commands using `uv run` (or activate `.venv` with `source .venv/bin/activate`). Sync dependencies with `uv pip sync requirements/clap.lock`.

## Resolving GitHub issues

- When solving an issue, create a dedicated branch, implement and verify the change, commit and push the scoped work, and open a pull request against the default branch.
- Link the pull request to the issue using a closing reference such as `Closes #2` in its description. Include the resulting behavior, relevant verification, and material limitations.
- Keep the issue open while the pull request is under review; let merging the linked pull request close it. Do not merge the pull request unless the user asks.
- Record the pull request link and review/merge state in the relevant task and project status. Include the pull request URL in the final response.
- Apply this workflow by default when the user asks to solve an issue; do not stop at local changes or close the issue before opening its pull request. Follow any explicit user exception.

## Maintain memory

- Update `docs/status.md` after meaningful work: current state, completed work, next actions, and blockers.
- Record durable choices and their reasons in `docs/decisions.md`.
- Update `docs/context.md` when the research scope or confirmed requirements change.
- Store source summaries in `docs/literature/` and reproducibility notes in `docs/experiments/`.
- Store data specifications in `docs/datasets/`, technical explanations in `docs/design/`, proposed benchmarks in `docs/evaluation/`, and writing/export notes in `docs/manuscript/`. Register notes in their section indexes; use `docs/templates/note.md` and `docs/templates/experiment.md` where appropriate.
- Context owns confirmed scope; decisions own rationale; design owns explanations; roadmaps/tasks own execution; experiment notes own measured evidence. Link to owners instead of repeating details. Label state, update date and related records; do not present predictions or download integrity as annotation/semantic-quality validation.
- Keep memory concise and factual. Distinguish confirmed facts, proposals, and open questions; link to files instead of duplicating their contents.
- Save every new roadmap in `docs/roadmaps/` using `docs/templates/roadmap.md` and register it in `docs/roadmaps/index.md`. Create actionable task records using `docs/templates/task.md` and register them in `docs/tasks/index.md`.
- Allocate permanent sequential `RM-NNN` and `TASK-NNN` IDs from the registries; never reuse IDs. Follow the status and retrieval rules in `docs/README.md`.
- After meaningful progress, update the relevant record, its registry row, and `docs/status.md`. Mark tasks done only with acceptance evidence; retain completed and superseded records with replacement links.
