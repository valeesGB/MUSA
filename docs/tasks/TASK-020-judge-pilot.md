# TASK-020: Pilot shortlisted judges and run reliability controls

| Field | Value |
| --- | --- |
| ID | TASK-020 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | in_progress |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | [TASK-017](TASK-017-judge-pools.md), [TASK-019](TASK-019-judge-adapters.md) |
| GitHub issue | [#37](https://github.com/valeesGB/MUSA/issues/37) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M4: Reliability and retrieval study](https://github.com/valeesGB/MUSA/milestone/9) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation` |

## Objective

Measure pilot reliability and select or reject judges using the frozen criteria before final evaluation. Parent milestone: M4.

## Prerequisites and constraints

Dependencies: [TASK-017](TASK-017-judge-pools.md), [TASK-019](TASK-019-judge-adapters.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Execution authorized on 2026-11-06; deterministic pilot implementation is complete and the frozen sequential run is active.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Use protocol v1.2 and PR #46’s accepted adapters, with all frozen counts and thresholds unchanged.

## Implementation steps

1. Run shortlisted judges on the pilot split with repeated presentations, order swaps and frozen negative/identity/leakage controls.
2. Measure score stability, preference reversals, control sensitivity, abstentions, failures, coverage, latency and usage cost by family.
3. Compare human overlap only if validated matched human data exist; document remaining collection requirements.
4. Apply predeclared thresholds, report every failed control and freeze the final shortlist/settings or record a no-go with a versioned protocol amendment.

## Deliverables

- Pilot manifests/judgments, control summaries and a registered dated experiment report.
- A justified final shortlist/settings freeze, or an explicit no-go and remediation plan.

## Acceptance criteria

- [ ] All predefined reliability controls and repeats run on the pilot split with complete trial and failure denominators.
- [ ] Stability, order bias, control sensitivity, leakage, abstentions, coverage, latency and cost are reported by judge family.
- [ ] Shortlisting follows TASK-016 thresholds and records failures/exclusions; final data are not used for selection or prompt tuning.
- [ ] Human comparison uses validated matched observations and reports overlap/uncertainty, or explicitly records unavailable human data and withholds agreement claims.
- [ ] A versioned final judge/prompt/decoding freeze or evidence-backed no-go is recorded before TASK-021 proceeds.

## Verification evidence

Implementation commit `09fb9c8`; [draft PR #47](https://github.com/valeesGB/MUSA/pull/47) targets main and includes prerequisite PRs #42–#46. Issue #37 stays open; no merge authorized.

Implementation: 73 focused judging checks pass, including ten study checks. Pilot results pending. Required verification: Recompute pilot/control summaries from saved judgments, inspect failures and check selection against frozen thresholds. Verify final-split isolation and any human matching.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: Complete sequential family runs, independently recompute gates and publish the scoped PR. Stop before TASK-021.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.
