# TASK-020: Pilot shortlisted judges and run reliability controls

| Field | Value |
| --- | --- |
| ID | TASK-020 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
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
Execution completed on 2026-11-06 with an empty eligible shortlist/no-go for final inference. Hosted attempts remain operationally pending, not classified as measured no-go.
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

- [x] All predefined reliability controls and repeats run on the pilot split with complete trial and failure denominators.
- [x] Stability, order bias, control sensitivity, leakage, abstentions, coverage, latency and cost are reported by judge family.
- [x] Shortlisting follows TASK-016 thresholds and records failures/exclusions; final data are not used for selection or prompt tuning.
- [x] Human comparison uses validated matched observations and reports overlap/uncertainty, or explicitly records unavailable human data and withholds agreement claims.
- [x] A versioned final judge/prompt/decoding freeze or evidence-backed no-go is recorded before TASK-021 proceeds.

## Verification evidence

[Registered experiment](../experiments/2026-11-06-judge-reliability-pilot.md) and
[complete tables/evidence](../experiments/artifacts/judge-reliability-pilot-v1.2/summary.md).
74 focused tests pass. Independently reparse 392 valid raw responses, confirm 13
malformed responses and recount 37 applicable gate comparisons from saved runs
and sanitized bundles. All original pool/input hashes and split policies are
unchanged; all 75 slots and all 42 units remain accounted for.

Local: 102 presentations, measured no-go. Caption/text: 112 presentations plus
43 independent captions, measured no-go. Hosted initial and fresh paced attempts:
102 presentations each, no missing work, resource-aware pending decisions. Every
frozen control/repeat has a saved trial/failure denominator; failures are retained.
Human observations zero; no excluded first-try access or new collection.

No eligible exact configuration: all four saved receipts block final inference.
This completes the current frozen pilot and no-go selection deliverable; it does
not establish hosted reliability or roadmap/study completion. Future remediation
requires a separately versioned change, development-only work and fresh full pilot.
TASK-021 was not started.

Runtime source freeze `a540056`; hosted pacing CLI at `ba5c762` has its own hash
in the fresh configuration. [PR #47](https://github.com/valeesGB/MUSA/pull/47)
targets main, includes unmerged prerequisite PRs #42–#46, and remains open,
unmerged. Issue #37 stays open until merge; no merge authorized.

## Blockers and next action

- Current pilot deliverable has no implementation blocker: complete negative
  selection evidence is recorded. Hosted candidate availability remains pending
  after bounded server/rate failures, including one full fresh paced recovery.
- TASK-021 is gated off: the eligible shortlist is empty. No final inference until
  a later versioned/remediated configuration passes a fresh complete pilot.
- Next action: review PR #47. Keep all current failures, defer pending candidates,
  and stop before TASK-021. No paid calls or human collection authorized.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.

- 2026-11-06: Completed frozen pilot/selection with local and caption no-go, hosted resource-aware pending records and no final-inference-eligible configuration; 74 tests and independently verified evidence in PR #47.
