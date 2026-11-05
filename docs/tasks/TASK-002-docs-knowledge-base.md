# TASK-002: Make docs a navigable research knowledge base

| Field | Value |
| --- | --- |
| ID | TASK-002 |
| Parent roadmap | none |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| Dependencies | none |

## Objective

Implement the user-supplied documentation reorganization plan: a question-based
hub, purpose-specific sections and clear authority/history without losing content.

## Prerequisites and constraints

- Preserve existing working-tree edits, manuscript, implementation and datasets.
- Retain RM-001/TASK-001 IDs, statuses and acceptance evidence.
- Preserve historical logs and proposals; do not turn predictions or file
  integrity into annotation/semantic-quality evidence.

## Implementation steps

1. Read startup memory and planning records; snapshot the starting working tree.
2. Move/split notes by purpose; archive original logs and mixed retrieval note.
3. Add hub/indexes, scope/state labels and replacement links; update navigation,
   instructions and templates.
4. Verify local links, reachability, preserved prose and unrelated-file hashes.

## Deliverables

- [Knowledge-base hub](../README.md), section indexes and purpose-specific notes.
- Concise status and topic-grouped decisions, with historical records accessible.
- [Migration and verification evidence](../experiments/2026-11-05-docs-reorganization.md).

## Acceptance criteria

- [x] Every substantive note is reachable through the hub and a section index.
- [x] Local Markdown links resolve, including heading fragments; machine-specific links are replaced.
- [x] Existing planning IDs, statuses, relationships and audit acceptance evidence are preserved.
- [x] Confirmed scope, proposals, recorded observations and superseded history are distinct.
- [x] Preservation review finds no lost original note content or unrelated file changes.

## Verification evidence

On 2026-11-05, the documentation checker passed across 42 Markdown files and
312 local links, with all 36 docs notes reachable and membership checked across
10 section indexes. Snapshot comparisons preserved three archive bodies, four
moved notes, all original dataset blocks, existing registry rows and TASK-001's
audit acceptance evidence. All 87 pre-existing files outside the documentation
edit scope were byte-identical to the starting snapshot. `git diff --check` passed.
Manual review confirmed scope/state labels and replacement links; see the
[migration record](../experiments/2026-11-05-docs-reorganization.md) for details and limits.

## Blockers and next action

- Blockers: none.
- Next action: none for this task; the independent catalog audit remains TASK-001.

## Related files and memory

[Decisions](../decisions.md), [status](../status.md), [archive](../archive/index.md).

## Change history

- 2026-11-05: Created from the user's supplied migration plan; implementation begun.
- 2026-11-05: Completed migration and acceptance checks; existing audit/planning statuses preserved.
