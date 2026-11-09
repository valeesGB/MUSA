# TASK-021: Run frozen evaluation and compare human/model judgments

| Field | Value |
| --- | --- |
| ID | TASK-021 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | cancelled |
| Created | 2026-11-06 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-020](TASK-020-judge-pilot.md) |
| GitHub issue | [#38](https://github.com/valeesGB/MUSA/issues/38) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M4: Reliability and retrieval study](https://github.com/valeesGB/MUSA/milestone/9) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation` |

## Retirement — 2026-11-07

RM-002 discontinued; issue closed as not planned because further delivery to
main is cancelled. This task was not completed. Historical planning is retained in the [preserved task record](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/tasks/TASK-021-judge-study.md).
The original planning body below is historical; no further execution is planned.

## Historical objective

Run the frozen retrieval evaluation and assess judge behavior and retrieval rankings, with human agreement claims conditional on usable human data. Parent milestone: M4.

## Prerequisites and constraints

Dependencies: [TASK-020](TASK-020-judge-pilot.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Planning only as of 2026-11-06; evaluation implementation has not started.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Verify the pilot go decision and all frozen hashes, then execute selected judges on the final blinded pools with immutable run manifests.
2. Aggregate predefined per-query/system top-5 results, coverage/failures, uncertainty and reliability controls without changing prompts or retrieval settings.
3. Validate human data availability, matching and independence; analyze agreement only on comparable observed units and specify further collection if needed.
4. Separate model-derived retrieval conclusions, annotation compliance and human findings; publish all exclusions and deviations.

## Deliverables

- Final run manifests, judgments, analysis outputs and a registered dated experiment report.
- Human/model overlap and agreement analysis when prerequisites hold; otherwise an explicit pending human-comparison record.

## Acceptance criteria

- [ ] Final execution uses only frozen eligible judges, prompts, splits, pools and retrieval settings with complete input/output provenance.
- [ ] All prespecified model-derived retrieval metrics, uncertainty, control outcomes, missing slots, abstentions and failures are reported with denominators.
- [ ] Human agreement analysis requires validated independent matched human observations and reports sample counts, overlap and uncertainty; unavailable data leave that analysis pending.
- [ ] No exhaustive Recall@k or ground-truth semantic claim is inferred from pooled top-5 model judgments; caption and direct-audio evidence remain distinguishable.
- [ ] Analysis reruns reproduce reported tables from saved judgments; deviations are dated and final outcomes are not used to retune the study.

## Verification evidence

Not started. Required verification: Verify frozen hashes and completeness, rerun analysis, and independently audit human matching and metric denominators. TASK-021 cannot be marked done with its planned human comparison pending.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: After a TASK-020 go decision, run frozen evaluation; obtain usable matched human data before completing human-comparison acceptance.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.
