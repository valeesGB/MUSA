# TASK-016: Freeze scoring rubrics, splits, controls, and analysis protocol

| Field | Value |
| --- | --- |
| ID | TASK-016 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | [TASK-015](TASK-015-judge-survey.md) |
| GitHub issue | [#33](https://github.com/valeesGB/MUSA/issues/33) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M1: Evidence and protocol](https://github.com/valeesGB/MUSA/milestone/6) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation`, `documentation` |

## Objective

Freeze a versioned development/pilot/final protocol before final judge outputs are inspected. Parent milestone: M1.

## Prerequisites and constraints

Dependencies: [TASK-015](TASK-015-judge-survey.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Protocol frozen on 2026-11-06 before any judge inference.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Define anchored pointwise rubrics, preference/tie/abstention rules and which dimensions audio versus captions can support.
2. Specify query/duplicate-group split isolation, calibration-only examples, top-5 pooling, blinding, repeats, order swaps, negative controls and leakage checks.
3. Predeclare judge selection and reliability thresholds, missing/failure denominators, aggregation, uncertainty, agreement measures and human-data gates; hash the frozen protocol.

## Deliverables

- A registered protocol under docs/evaluation/ and a versioned, hashable machine-readable protocol specification.
- Rubric/prompt templates, split/control definitions, selection rules and a human/model comparability plan.

## Acceptance criteria

- [x] Anchored semantic-fit, musical-constraint-fit and production-usability rubrics define score ranges, ties, abstentions and unsupported dimensions.
- [x] Development/pilot/final splits and duplicate-group leakage rules are specified; tuning on final judgments is prohibited.
- [x] Repeat, order-swap, identity, mismatched-audio, silence/corrupt-input and metadata-leakage controls have predefined interpretation and reliability thresholds.
- [x] Analysis specifies units, denominators, missingness, uncertainty, agreement/correlation and retrieval aggregation without assuming exhaustive relevance labels.
- [x] A dated version/hash freeze and human-data prerequisite are recorded before final execution; model-only results cannot establish human agreement.

## Verification evidence

[Protocol](../evaluation/judge-protocol-v1.md), immutable bundle and seven passing tests establish split/hash/capability/threshold validation. Synthetic interpretation: ties are preferences without invented pointwise scores; an empty ranking retains five unknown slots and utility lower bound zero; errors remain in scheduled denominators. Freeze SHA-256: `58fa5e492cddbe0984fda8121114ae2cfbbd44abbac5e71e94d433c0bdb79115`. Required verification: Validate the protocol specification and walk through synthetic ties, empty rankings, failures and split overlap. Review the hash freeze and ensure all analysis/selection choices precede final execution.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: After TASK-015, draft and freeze the protocol with all numeric thresholds and sample sizes resolved.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.

## Delivery

Branch `issue-33-protocol`; [PR #43](https://github.com/valeesGB/MUSA/pull/43) is open for review against main, unmerged. Issue #33 remains open until merge.
