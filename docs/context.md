# Project context

## Confirmed requirements

- Bachelor's thesis workspace with separate research code and manuscript source.
- Coding agents edit project files; the manuscript is viewed in VS Code.
- `docs/` provides persistent project memory.
- The abstract includes the general pipeline and both detailed retrieval
  diagrams. The user explicitly removed the former two-page limit.
- Structure the abstract under a descriptive title, with a general introduction
  and pipeline followed by a section explaining indexing and multimodal
  retrieval with the two detailed diagrams. Avoid explicit thesis-focus labels
  in the diagram legend and captions; retain icon-led visual summaries.

## Research scope

- Proposed topic from `thesis/chapters/00-abstract.tex`: assisted music production
  using multimodal RAG over audio libraries, a composition engine, and REAPER
  controlled through MCP. Working title: “MUSA: Agente per la composizione
  musicale con RAG multimodale audio-testo e controllo della DAW tramite MCP”.
- Confirmed name: MUSA — Multimodal Understanding and Sound Arrangement.
- Research questions and expected contribution: TODO.
- Retrieval work is tracked in [RM-001](roadmaps/RM-001-multimodal-retrieval.md).
  Confirmed first deliverable: reusable Python retrieval engine and CLI accepting
  English-only semantic text and explicit musical constraints. Build incrementally
  on the 400-loop FSLD proxy, then evaluate on the full library. The
  [download record](experiments/2026-11-05-fsld-download.md) reports 9,486 WAV
  files with verified integrity; annotation correctness is still unaudited.
- Confirmed resource/evaluation choices: offline GPU access elsewhere, portable
  extraction artifacts, automatic evaluation only. Perceived stylistic relevance
  remains unvalidated without independent judgments.
- LLM query interpretation, reference-audio queries, composition, and REAPER
  integration are deferred beyond the first retrieval task. Acoustic features,
  CLAP, BM25, and fusion remain proposed methods pending implementation/experiments.

## Requirements to confirm

- University template, citation style, and submission format.
- Manuscript language, deadline, supervisor, and degree programme.
- Exact model checkpoint, extraction parameters, external GPU environment, and
  benchmark specification; track these in RM-001 and linked tasks.

The generic LaTeX layout is a starting point, pending university requirements.

## Related records

[Knowledge base](README.md), [current status](status.md), [decisions](decisions.md),
and [dataset specification](datasets/fsld.md). TODO: reconcile the older 9,455
count with the recorded 9,486 files, and audit annotation provenance through
[TASK-001](tasks/TASK-001-catalog-audit.md). This reorganization does not resolve it.
