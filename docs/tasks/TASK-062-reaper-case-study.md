# TASK-062 · Run qualitative thesis case study and publish reproduction guide

| Field | Value |
| --- | --- |
| ID | TASK-062 |
| Parent roadmap | [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) |
| Status | todo |
| Created | 2026-11-20 |
| Updated | 2026-11-20 |
| Dependencies | [TASK-061](TASK-061-reaper-mcp-integration.md) |

## Objective

Run 1–2 documented qualitative prompt-to-REAPER case studies (including an iterative track swap) and publish a reproducible setup guide and dated evidence record for Milestone 4 of [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md).

## Prerequisites and constraints

- Verified end-to-end MUSA + REAPER MCP workflow from [TASK-061](TASK-061-reaper-mcp-integration.md).
- Keep large raw audio outside Git; store only text artifacts, JSON retrieval receipts, `.rpp` text snapshots or lightweight figures as appropriate.
- State clearly that qualitative workflow demonstrations do not establish perceptual musical quality, stylistic optimality, or human-listening validation.

## Implementation steps

1. Execute 1–2 fixed qualitative production case studies from natural-language request through MUSA hybrid retrieval to an editable multitrack REAPER timeline, followed by at least one listen-and-revise swap of a single track.
2. Save the exact retrieval JSON responses, software/model/MCP commit pins, and REAPER timeline evidence (`.rpp` snapshot and/or screenshots).
3. Publish a dated experiment/demonstration record in `docs/experiments/` registered in `docs/experiments/index.md`, together with a clean reproduction guide documenting setup steps, observed upstream REAPER MCP quirks, and explicit methodological limits.

## Deliverables

- Dated qualitative case-study record in `docs/experiments/` with saved retrieval responses and REAPER timeline artifacts.
- Reproducible setup guide documenting pinned versions, client/bridge setup, and explicit limitations.

## Acceptance criteria

- [ ] Dated experiment/demonstration record in `docs/experiments/` captures exact commands, pinned versions/commits, saved `musa-retrieve` / MCP responses, and REAPER timeline artifacts for at least one end-to-end multitrack case study including a revision step.
- [ ] Reproduction instructions allow re-running the retrieval-to-REAPER workflow on a clean local setup with REAPER installed.
- [ ] Limitations explicitly separate workflow demonstration from perceptual musical quality and note any observed upstream REAPER MCP quirks.

## Verification evidence

Not started. Record commands, saved artifacts, outcomes, dates, and links to evidence; do not mark acceptance criteria complete without verification.

GitHub issue: [Issue #130](https://github.com/valeesGB/MUSA/issues/130).

## Blockers and next action

- Blockers: Waiting on [TASK-061](TASK-061-reaper-mcp-integration.md).
- Next action: Execute the qualitative case study and publish the reproduction guide after `TASK-061` completes.

## Related files and memory

- Parent roadmap: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md) ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126))
- Registry: [Task registry](index.md)

## Change history

- 2026-11-20: Created draft task ([Issue #130](https://github.com/valeesGB/MUSA/issues/130)).
