# TASK-019: Implement local, hosted, and caption-based adapters with resumable execution

| Field | Value |
| --- | --- |
| ID | TASK-019 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-018](TASK-018-judge-contracts.md) |
| GitHub issue | [#36](https://github.com/valeesGB/MUSA/issues/36) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M3: Judge execution](https://github.com/valeesGB/MUSA/milestone/8) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation` |

## Retirement — 2026-11-07

RM-002 discontinued; issue closed as not planned because further delivery to
main is cancelled. Completed acceptance evidence is retained in the [preserved task record](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/tasks/TASK-019-judge-adapters.md).
The original planning body below is historical; no further execution is planned.

## Historical objective

Implement the specified judge families and a resumable runner without starting the frozen retrieval study. Parent milestone: M3.

## Prerequisites and constraints

Dependencies: [TASK-018](TASK-018-judge-contracts.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Planning only as of 2026-11-06; evaluation implementation has not started.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Implement local direct-audio, hosted direct-audio and caption-generation-plus-text-judge adapters against TASK-018 contracts using TASK-015 candidates.
2. Add validated parsing, bounded retries/timeouts, usage accounting, explicit abstentions/errors and isolated optional environments.
3. Add manifest-bound caching, atomic persistence, interruption/resume and command-line run/export support.
4. Run synthetic/offline fault checks and bounded real smoke tests when the required models, credentials and budget are available.

## Deliverables

- Reusable adapters in src/, repeatable runner commands in scripts/, scoped dependency definitions and usage documentation.
- Behavioral tests and dated smoke/resume evidence with manifests and sanitized output examples.

## Acceptance criteria

- [ ] At least one adapter for each of the local, hosted and caption-based families produces schema-valid judgments with complete provenance.
- [ ] The runner resumes interrupted jobs without duplicate successful work and invalidates stale cache entries when bound inputs/settings change.
- [ ] Malformed output, corrupt/missing audio, timeout, rate limit and unavailable credentials produce explicit bounded failure accounting.
- [ ] Caption generation and text judgment retain separate model/prompt/input hashes and cache provenance.
- [ ] Offline behavioral checks and bounded real smoke tests are recorded for every family; unavailable resources remain explicit blockers, not simulated acceptance.

## Verification evidence

Not started. Required verification: Use uv-run targeted tests for adapter validation, faults and resume/cache behavior. Record real smoke commands, model revisions, environment, cost/latency and any unavailable family.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: After TASK-018, implement adapters and the resumable runner; confirm resources before paid execution.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.
