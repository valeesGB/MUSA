# Documentation reorganization and verification

## State

Documentation migration completed with passing acceptance checks. This record
contains documentation checks only, not new dataset or retrieval measurements.

## Updated

2026-11-05.

## Related records

[Experiment index](index.md), [TASK-002](../tasks/TASK-002-docs-knowledge-base.md),
[knowledge-base hub](../README.md), [decisions](../decisions.md),
[archive](../archive/index.md).

## Inputs and constraints

The user's supplied migration plan, startup memory and existing RM-001/TASK-001
records were the inputs. Work began with existing tracked and untracked changes;
a temporary snapshot captured the content and SHA-256 of all 109 non-ignored
files before edits. No dataset audit, source re-verification, implementation
change or manuscript build was part of this task.

## Migration map

| Former path under docs/ | New home |
| --- | --- |
| `experiments/datasets.md` | [FSLD specification](../datasets/fsld.md); secondary descriptions and full historical priority table in [alternatives](../datasets/alternatives.md) |
| `experiments/retrieval-metrics.md` | [Metric definitions/proposals](../evaluation/retrieval-metrics.md) |
| `experiments/ablation-study.md` | [Comparison proposal](../evaluation/ablation-study.md) |
| `experiments/fsld-download.md` | [Dated integrity record](2026-11-05-fsld-download.md) |
| `thesis-outline.md` | [Writing outline](../manuscript/outline.md) |
| `literature/multimodal-retrieval.md` | [Archived original](../archive/2026-11-02-multimodal-retrieval.md), split into [source summaries](../literature/index.md), [design](../design/multimodal-retrieval.md), [exports](../manuscript/exports.md) |
| Long `status.md` / `decisions.md` | [Status history](../archive/2026-11-05-status-log.md) / [decision history](../archive/2026-11-05-decisions-log.md); concise startup files remain in place |

New indexes describe purpose and state. Current context/scope takes precedence
over historical proposals. Archive bodies preserve the original prose; only
local Markdown link destinations are rebased. Historical inline paths stay
verbatim, with a lookup table in the archive index. The mixed note's original
body is retained in full. No permanent IDs were reused; TASK-002 is standalone.

## Verification method and commands

Run from the repository root using the available Python 3 standard library and
Git. Temporary validation inputs are `/tmp/bsc-kb-before.json` (starting snapshot)
and `/tmp/check_bsc_docs.py` (checks), outside the repository:

```sh
python3 /tmp/check_bsc_docs.py
git diff --check
git diff --stat
git status --short
```

The checker enumerates non-ignored Markdown files, parses local Markdown targets,
checks destination files and heading fragments, traverses links from the hub,
and verifies each section's notes appear in its index. It rejects machine-specific
machine-specific file URLs. Preservation checks compare archived bodies and retained moved
prose against the initial snapshot (normalizing only intentional link/heading
changes), and verify hashes outside the authorized documentation changes.
It also checks RM-001/TASK-001 status, relationships and audit acceptance evidence.

## Observations

- Checked 42 non-ignored Markdown files and 312 local links: all destination files
  and heading fragments resolve; no machine-specific file URLs remain.
- All 36 docs Markdown notes are reachable from the hub; every section note is
  directly linked by its index across 10 sections (including planning/templates).
- Snapshot comparisons passed for the three original archive bodies, four moved
  notes and all dataset blocks split between FSLD and alternatives. Intentional
  differences are link destinations/display paths, state banners, and the
  documented evaluation heading/target labels. No original dataset priority-table
  row or evaluation prediction was discarded.
- RM-001 remains `draft`, TASK-001 remains `todo`; their existing registry rows,
  relationships, audit checkboxes and verification-evidence text are preserved.
- All 87 pre-existing files outside the documentation edit scope match the starting
  SHA-256 snapshot, including implementation, tests, manuscript, `.gitignore` and
  the existing untracked dataset-verification script. Data artifacts were not touched.
- `git diff --check` passed. Review of the changed-file inventory found only
  authorized documentation/instruction edits beyond the starting working tree.
- Manual content review confirmed explicit labels for historical semantic targets,
  numerical ablation predictions, broader DAW work, catalog-provenance uncertainty
  and historical export page indices. Current guidance points to owning records.
- TASK-002 is complete; no audit acceptance criteria were marked complete in TASK-001.

## Limits and unresolved work

- The temporary snapshot/checker are session verification aids, not versioned
  research artifacts; the migration map and check method above remain in Git.
- Existing dataset integrity observations and six-test result are carried forward,
  not rerun. No LaTeX was edited, so `make thesis` was not needed for this change.
- The 9,455 versus 9,486 discrepancy and annotation provenance remain TODOs in
  [TASK-001](../tasks/TASK-001-catalog-audit.md); no audit criteria are completed here.
- Historical semantic targets, numerical ablation predictions, broader DAW work
  and export page indices remain proposals/history, with explicit scope limits.
- Source summaries retain the original verification date and existing BibTeX keys;
  unknown publication metadata remains TODO rather than invented.
