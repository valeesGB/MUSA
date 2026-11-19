# TASK-052 — Expand and rerun RM-005 retrieval

| Field | Value |
| --- | --- |
| ID | TASK-052 |
| Parent roadmap | [RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) |
| Status | done |
| Created | 2026-11-18 |
| Updated | 2026-11-19 |
| Dependencies | TASK-048, TASK-051 |

[PR #115](https://github.com/valeesGB/MUSA/pull/115) integrates this task and its prerequisite commits into main.

## Objective

Double the held-out corpus from 64 to 128 clips and rerun CLAP,
MuQ-MuLan Large, CLaMP 3 SAAS, PANNs Cnn14 and both references.

## Prerequisites and constraints

Use the frozen prompts, queries, generator, model assets and benchmark scoring.
Preserve the original corpus and rankings. Add 16 held-out seeds per instrument
and use the original development split for smoke tests.

## Implementation steps

1. Freeze the expansion under `benchmarks/single-instrument-expanded-v1/`.
2. Import verified original clips into a separate bundle and generate the additions.
3. Rerun retrieval and save checksummed rankings and replayable reports including
   recall@16 and recall@32.

## Deliverables

- Expanded protocol, local audio bundle, full rankings and reproducibility record.

## Acceptance criteria

- [x] 64 new usable clips with verified WAV and PCM hashes and disjoint seed splits.
- [x] Six complete sets of rankings and portable, deterministic report replay.
- [x] Results include acoustic drum kit and explain the new recall@5 ceiling.

## Verification evidence

[Experiment record](../experiments/2026-11-18-rm005-expanded-retrieval.md). The saved rankings also reproduce
the Hit@k, precision@k, and recall@k plot for all six methods. [PR #124](https://github.com/valeesGB/MUSA/pull/124)

## Blockers and next action

The 128-clip benchmark and portable replay are complete.

## Related files and memory

[TASK-051](TASK-051-rm005-retrieval-alternatives.md) and the [task registry](index.md).

## Change history

- 2026-11-18 — Registered the user-requested expansion and rerun.
