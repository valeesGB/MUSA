# RM-006 · Retrieval by instrument and production effect

| Field | Value |
| --- | --- |
| ID | RM-006 |
| Status | completed |
| Created | 2026-11-18 |
| Updated | 2026-11-19 |
| Supersedes | none |
| Replaced by | none |

## Goal and completion criteria

Measure how well CLAP, MuQ-MuLan Large and CLaMP 3 SAAS retrieve samples
with a requested solo instrument and production effect. Complete the roadmap
when the audited corpus and replayable retrieval evidence satisfy all three
milestone gates. There is no minimum model score.

## Scope and requirements

Use newly generated audio. Cross RM-005's four instruments with dry, hall
reverb, delay, low-pass filtering and overdrive. Schedule 800 attempts,
including 640 held out. Labels record instrument and effect requested in
the generation prompt. Audible effect presence remains unverified.

## Assumptions, proposed defaults, and open questions

Reuse the RM-005 generator, ten-second settings and pinned retrievers.
The [frozen protocol](../evaluation/instrument-effect-protocol-v1.md) owns
exact prompt suffixes, seed splits, vocabulary sources and scoring design.
The frozen receipt binds the resource limits and literal queries.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Freeze the protocol | Version prompts, queries, settings, resource caps and metrics | Checksummed inputs verified before generation | [TASK-053](../tasks/TASK-053-instrument-effect-protocol.md) |
| 2 | Generate and audit the corpus | Reuse the RM-005 runner and publish a portable ledger with local WAVs | All attempts reconciled, hashes verified and score eligibility reported | [TASK-054](../tasks/TASK-054-instrument-effect-corpus.md) |
| 3 | Run retrieval and publish evidence | Verify development runs, rank held-out audio and publish dated failure analysis | Fixtures pass and saved rankings reproduce the report without inference | [TASK-055](../tasks/TASK-055-instrument-effect-retrieval.md) |

## Interfaces and behavior

Add effect IDs to generation requests and target queries. Key generation
attempts by instrument, effect and seed. Retain labels and seeds in the
evaluation manifest and give the retrievers only query text and audio.

## Validation strategy

Use within-instrument AP as primary and report full-catalog AP and precision@5,
paired model differences and same-seed effect comparisons with complete-pair
denominators. Include seeded random and exact prompt-label references and
instrument-only controls. Apply the audit gates in the frozen protocol before
aggregate scoring.

## Related memory

[Project context](../context.md), [status](../status.md),
[RM-005](RM-005-single-instrument-generated-retrieval.md) and its
[expanded experiment](../experiments/2026-11-18-rm005-expanded-retrieval.md).

## Progress and next action

All three milestone gates have supporting evidence. The task PRs were merged
into `dev/rm-006-instrument-effect-retrieval` in dependency order. [protocol #121](https://github.com/valeesGB/MUSA/pull/121),
[corpus #122](https://github.com/valeesGB/MUSA/pull/122) and
[retrieval #123](https://github.com/valeesGB/MUSA/pull/123). Integration into main is tracked in [integration PR #125](https://github.com/valeesGB/MUSA/pull/125).
[Tracker #117](https://github.com/valeesGB/MUSA/issues/117).

## Change history

- 2026-11-18 — Registered the draft and three tasks.

- 2026-11-19 — Verified all three milestone deliverables. [Retrieval evidence](../experiments/2026-11-19-rm006-instrument-effect-retrieval.md) records the results.
