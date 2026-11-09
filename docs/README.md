# Research knowledge base

Start with [context](context.md), [current status](status.md), and
[decisions](decisions.md). The manuscript lives in `thesis/`; these notes preserve
research context and evidence between sessions.

## Find an answer

| Reader's question | Entry point |
| --- | --- |
| What is this project and what is confirmed? | [Context](context.md) |
| What works now, and what comes next? | [Current status](status.md) |
| Why was a choice made? | [Decisions by topic](decisions.md) |
| What work is planned? | [Roadmaps](roadmaps/index.md) and [tasks](tasks/index.md) |
| How is retrieval intended to work? | [Design](design/index.md) |
| What data and references support it? | [Datasets](datasets/index.md) and [literature](literature/index.md) |
| How will it be evaluated? | [Evaluation](evaluation/index.md) |
| What has actually been run? | [Experiments and verification](experiments/index.md) |
| How is the manuscript organized? | [Manuscript](manuscript/index.md) |
| Where are older proposals and logs? | [Archive](archive/index.md) |
| How do I create a memory record? | [Templates](templates/index.md) and the conventions below |

## Ownership and document state

Context owns confirmed scope and open requirements; decisions own choices and
rationale; design owns technical explanations; dataset notes own data
specifications; literature notes own source summaries. Roadmaps/tasks own
execution plans and acceptance evidence. Experiment notes own commands, measured
observations and their limits. Manuscript notes own writing plans and exports.
Link to the owning record instead of duplicating details.

Section indexes list each note's purpose and state. New substantive notes use
lightweight `State`, `Updated` (ISO date) and `Related records` headings; planning
records keep their established field tables and permanent IDs. Use these distinctions:

- **Confirmed**: supported requirement or adopted choice, traceable to context/decisions.
- **Proposed**: method, protocol, threshold or expectation awaiting implementation/validation.
- **Recorded observations**: what a dated run actually measured, with reproducibility limits.
- **Historical / superseded / deferred**: retained for reference; follow replacement links
  before using it as guidance. Archive prose is historical even when it says “current”.

Use TODO for missing information. Keep unresolved dataset counts and label
provenance linked to [TASK-001](tasks/TASK-001-catalog-audit.md); successful
file-integrity checks do not resolve musical ground truth. No secrets or sensitive
raw data belong in these notes.

## Note conventions

- Literature: one note per source, with citation key, verified metadata, DOI/URL,
  relevant findings, limits, and manuscript links. Label unverified metadata TODO.
- Experiments: one dated record per run (`YYYY-MM-DD-short-name.md`), with question,
  revision, input versions/locations, environment, commands, parameters/seeds,
  outputs, observations and limits. Separate observations from interpretation.
- Keep specifications and proposed benchmarks in datasets/design/evaluation,
  rather than presenting them as completed experiments.
- Use repository-relative Markdown links and register each new note in its
  section index. Update backlinks when moving files; keep archived records reachable.
- Use the [research note](templates/note.md) and [experiment](templates/experiment.md)
  templates, or the planning templates below. No YAML or generated indexes are required.

## Save roadmaps and tasks

1. Allocate the next unused sequential ID from the appropriate registry:
   `RM-001`, `TASK-001`, and so on (at least three digits). IDs are permanent;
   never renumber or reuse them, including after cancellation or supersession.
2. Copy the relevant template to `roadmaps/RM-NNN-short-name.md` or
   `tasks/TASK-NNN-short-name.md`. Replace placeholders; mark unknowns `TODO`.
   Use ISO dates (`YYYY-MM-DD`) and repository-relative Markdown links.
3. Register every roadmap and task in its index. Save each new roadmap, and
   create linked tasks when work becomes actionable. A standalone task may use
   `none` for its parent roadmap; otherwise link both records to each other.
4. Separate user-confirmed requirements from proposed defaults, assumptions,
   observations, and open questions. A saved draft does not imply implementation
   has begun or that its technical proposals are established decisions.
5. After meaningful progress, update the record's status, updated date, evidence,
   blockers, and next action; synchronize its index row and the concise project
   status. Mark `done` only when acceptance criteria have supporting evidence.
6. Retain completed/cancelled records. For a replacement roadmap, mark the old
   record `superseded`, link its replacement, and link back from the new record.
   Record material plan changes with dates; do not erase prior results.

Roadmap statuses: `draft` (proposed), `active` (adopted for execution),
`completed` (exit criteria met), `superseded` (replaced), `cancelled` (discontinued).
Task statuses: `todo`, `in_progress`, `blocked`, `done`, `cancelled`.
Use `blocked` with a reason and an unblocking action. A draft roadmap can have
`todo` tasks; neither status authorizes unrelated work.

## Retrieve and resume

1. Read the normal startup files, then the roadmap registry. Follow the relevant
   roadmap and task links; use the task registry for standalone tasks.
2. If the ID or topic is known, use `fff` file discovery by ID (for example,
   `RM-001`) or content search for the ID/topic, then read the matching record.
   Use `rg` only when `fff` is unavailable or cannot perform the search.
3. Read linked decisions and experiment notes before resuming. Check dependencies,
   acceptance evidence, and the next action against current repository state.
4. Treat records as the source of detailed plans and task progress. Registries
   are navigation summaries; `status.md` is the project summary. Keep durable
   choices in `decisions.md`, scope in `context.md`, and measured evidence in
   experiment notes, linking rather than copying their contents.
