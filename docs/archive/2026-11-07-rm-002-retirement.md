# RM-002 retirement

## State

Confirmed user decision; research preserved separately from main.

## Updated

2026-11-07.

## Related records

[Archive index](index.md), [roadmap](../roadmaps/RM-002-audio-language-judges.md),
[status](../status.md), [task registry](../tasks/index.md).

## RM-002 retirement — 2026-11-07

The user discontinued RM-002. Its 10 implementation PRs (#42–47, #49, #51,
#53, #55) are closed without merging; tracker/task issues #31–39, #48, #50,
#52 and #54 are closed as not planned. This cancels further delivery to main,
not the completed implementation evidence. Five RM-002 milestones are retired
without asserting milestone acceptance. Planning PR #40 remains merged.

[Preserved implementation and evidence](https://github.com/valeesGB/MUSA/tree/archive/rm-002-research-2026-11-07)
include all original branch histories and 14 uncommitted snapshots. See the
[preservation inventory](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/archive/2026-11-07-rm-002-preservation.md).
TASK-015–020 and TASK-023–026 retain completed archived evidence; TASK-021–022
are cancelled. At retirement on 2026-11-07, RM-003 was draft with #56–65 open and PR #66 merged.
Its current generated-sample plan is owned by [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md).
Continue from main. Any FIGMA reuse must be extracted in a scoped change;
closed RM-002 PRs and their dependency chain are not integration prerequisites.
Earlier planning and review-state text below is historical where superseded here.

## Branch cleanup and verification — 2026-11-07

Removed 38 local and 21 remote obsolete branches after
checking every tip is reachable from the published preservation branch. The
[removed-ref inventory](2026-11-07-removed-branches.json) retains exact hashes.
Old worktrees were detached in place; directories, ignored artifacts and
uncommitted files were not removed. Branches retained: main, the research archive,
and the documentation retirement branch pending review. GitHub issue body links
to removed branches were pinned to their original commits before deletion.

Live readback verifies all 13 issues closed as not planned, all 10 PRs closed
without merging, all five RM-002 milestones closed, RM-003 issues #56–65 and six
milestones open, and planning PRs #40/#66 merged. Changed Markdown links and task
registry columns validate; all removed branch tips remain reachable.
`git diff --check` passes. Implementation, tests, scripts, requirements, benchmark
and thesis directories match main; application tests and thesis build were not
rerun for this documentation-only cleanup.

Retirement documentation: [PR #67](https://github.com/valeesGB/MUSA/pull/67), merged into main on 2026-11-09 after preserving the current RM-003 plan.
