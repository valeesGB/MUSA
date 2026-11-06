# TASK-019: Implement local, hosted, and caption-based adapters with resumable execution

| Field | Value |
| --- | --- |
| ID | TASK-019 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | blocked |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | [TASK-018](TASK-018-judge-contracts.md) |
| GitHub issue | [#36](https://github.com/valeesGB/MUSA/issues/36) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M3: Judge execution](https://github.com/valeesGB/MUSA/milestone/8) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation` |

## Objective

Implement the specified judge families and a resumable runner without starting the frozen retrieval study. Parent milestone: M3.

## Prerequisites and constraints

Dependencies: [TASK-018](TASK-018-judge-contracts.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Adapters and runner implemented 2026-11-06; successful real smoke acceptance remains blocked.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model revisions and protocol settings are frozen in TASK-015/016. No paid hosted calls are authorized.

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
- [x] The runner resumes interrupted jobs without duplicate successful work and invalidates stale cache entries when bound inputs/settings change.
- [x] Malformed output, corrupt/missing audio, timeout, rate limit and unavailable credentials produce explicit bounded failure accounting.
- [x] Caption generation and text judgment retain separate model/prompt/input hashes and cache provenance.
- [ ] Offline behavioral checks and bounded real smoke tests are recorded for every family; unavailable resources remain explicit blockers, not simulated acceptance.

## Verification evidence

[Execution verification](../experiments/2026-11-06-judge-execution.md) records
39 passing targeted tests, strict parsing and raw preservation, bounded retries,
atomic interruption/resume, cache invalidation, deterministic waveform serialization
and current-runtime validation. [Local smoke](../experiments/2026-11-06-local-judge-smoke.md)
and [caption smoke](../experiments/2026-11-06-caption-adapter-smoke.md) are real
bounded development runs with explicit malformed judgments, not successful
schema-valid acceptance. The hosted access probe records `unavailable_credentials`
and zero provider attempts. No pilot/final inference or paid calls.

## Blockers and next action

- Local pointwise/pairwise and caption text smoke responses fail the frozen schema;
  no valid ratings were fabricated. These candidates do not yet meet real-smoke acceptance.
- Hosted inference lacks credentials and verified free-only access. Offline HTTP
  fixtures are not a substitute for real hosted smoke.
- Next action: review the draft implementation PR. Any prompt/configuration
  remediation needs separately recorded development work and a fresh pilot under
  the protocol rules; keep final judging gated. Do not mark TASK-019 done or issue
  #36 closed while these criteria remain pending.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.

## Delivery

Branch `issue-36-judge-execution`; [draft PR #46](https://github.com/valeesGB/MUSA/pull/46) is open for review against main, unmerged. Issue #36 remains open.
