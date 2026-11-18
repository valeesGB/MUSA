# TASK-051 — Benchmark retrieval alternatives on the RM-005 pilot

| Field | Value |
| --- | --- |
| ID | TASK-051 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Dependencies | TASK-050, [PR #113](https://github.com/valeesGB/MUSA/pull/113) |

[PR #114](https://github.com/valeesGB/MUSA/pull/114) is open against main and depends on PR #113.

## Objective

Compare MuQ-MuLan Large, CLaMP 3 SAAS and the fixed-vocabulary PANNs Cnn14
with CLAP on the frozen 64 held-out clips and 12 queries.

## Prerequisites and constraints

Use pinned model files and isolated local runtimes. Smoke-test one development
clip per instrument before held-out inference. Limit each model to two hours
on one RTX A6000. Preserve the pilot and keep WAVs and checkpoints local.

## Implementation steps

1. Rank verified audio with each model. Use the original query strings for the
   free-text systems and a frozen query-ID mapping for PANNs.
2. Join generation intent for scoring. Replay the frozen CLAP, metadata and
   random rankings and compute average precision for all systems.
3. Publish the rankings, paired differences and verification in a PR against main.

## Deliverables

- Checksummed rankings, query and class metrics, macro averages, paired deltas,
  and a reproducible experiment record.

## Acceptance criteria

- [x] Each successful model yields all 12 rankings of 64 unique, hash-matched clips.
- [x] Each PANNs tag yields an identical ranking for all three phrasings.
- [x] Replay checks coverage, hashes, score order and metrics. Tests cover ties,
  missing candidates, duplicates, hash mismatches and nonfinite scores.
- [x] Report acoustic drum kit results and the limits of prompt-derived relevance.

## Verification evidence

The [experiment record](../experiments/2026-11-18-rm005-retrieval-alternatives.md)
links all 36 alternative rankings, the full metrics and paired differences.
All three models passed development smoke and held-out checks. Full-suite
verification passed with 328 tests and two existing warnings.

## Blockers and next action

Review the follow-up PR after pilot integration in PR #113.

## Related files and memory

[Frozen retrieval evidence](../experiments/2026-11-18-single-instrument-retrieval.md)
and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the follow-up comparison from the RM-005 integration head.
