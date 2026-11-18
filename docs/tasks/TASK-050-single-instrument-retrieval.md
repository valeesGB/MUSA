# TASK-050: Evaluate single-instrument retrieval and publish evidence

| Field | Value |
| --- | --- |
| ID | TASK-050 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | TASK-048, TASK-049 |

Pull request [PR #112](https://github.com/valeesGB/MUSA/pull/112) (open).

## Objective

Measure audio-only retrieval with prompt-derived and assessor-supported relevance.

## Prerequisites and constraints

Follow the owning roadmap. Preserve original release evidence and use the
single-target, automatic-only scope. Execution starts after protocol approval.

## Implementation steps

1. Build the held-out audio index and run frozen text queries and baselines.
2. Compute prompt-target metrics and assessor-supported top-five bounds where eligible. Verify artifact joins and deterministic report replay.

## Deliverables

- Rankings, stratified report and reproducibility record.

## Acceptance criteria

- [x] All planned queries reconcile, unresolved judgments remain visible, and the metrics replay from saved evidence.

## Verification evidence

[Retrieval evidence](../experiments/2026-11-18-single-instrument-retrieval.md) records all 36 full rankings, per-class and macro metrics, and identical local and published replay. All assessor judgments remain unknown.

## Blockers and next action

Submit the recorded results for integration review.

## Related files and memory

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and the [task registry](index.md).

## Change history

- 2026-11-18: Registered as part of the draft pilot.

- 2026-11-18: Evaluated 12 queries on 64 held-out clips with CLAP, exact prompt metadata and seeded random baselines. CLAP macro precision@5 was 0.95 and recall@5 was 0.296875 against prompt intent. Local and checksummed published evidence replay produced identical metrics. Independent judged coverage was zero.
