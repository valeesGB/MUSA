# TASK-022: Publish reproducibility guide and final evaluation report

| Field | Value |
| --- | --- |
| ID | TASK-022 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | cancelled |
| Created | 2026-11-06 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-021](TASK-021-judge-study.md) |
| GitHub issue | [#39](https://github.com/valeesGB/MUSA/issues/39) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M5: Reporting and reproduction](https://github.com/valeesGB/MUSA/milestone/10) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation`, `documentation` |

## Retirement — 2026-11-07

RM-002 discontinued; issue closed as not planned because further delivery to
main is cancelled. This task was not completed. Historical planning is retained in the [preserved task record](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/tasks/TASK-022-judge-report.md).
The original planning body below is historical; no further execution is planned.

## Historical objective

Publish an evidence-linked evaluation report and end-to-end reproduction guide covering all judge families and material limits. Parent milestone: M5.

## Prerequisites and constraints

Dependencies: [TASK-021](TASK-021-judge-study.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Planning only as of 2026-11-06; evaluation implementation has not started.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Document setup, artifact acquisition, pool generation, model/API configuration, run/resume and analysis commands using recorded versions.
2. Report judge selection/reliability, retrieval comparisons, human agreement and coverage only where the underlying evidence supports them.
3. Audit artifact manifests, access restrictions, provider drift, runtime/cost and all milestone criteria; update owning memory records.

## Deliverables

- A registered reproduction guide and final report with tables generated from preserved analysis artifacts.
- An artifact inventory, completion assessment and explicit limitations/future-work record.

## Acceptance criteria

- [ ] The guide provides reproducible commands, input/artifact hashes, environment/model/API versions and resume/analysis instructions for all evaluated families.
- [ ] Every reported number and research claim links to verified sources or recorded run artifacts; simulated fixtures are clearly identified.
- [ ] The report includes reliability controls, retrieval outcomes, human/model agreement evidence, coverage, missingness, cost/latency and uncertainty.
- [ ] Provider drift, restricted artifacts, caption information loss, small samples and incomplete relevance coverage are documented without unsupported generalization.
- [ ] All RM-002 milestone/completion criteria are assessed against evidence, registries/status are synchronized and outstanding prerequisites prevent a false completion claim.

## Verification evidence

Not started. Required verification: Follow the guide from the documented artifacts in a clean supported environment, reproduce report tables and audit all acceptance links. Record restrictions that prevent exact hosted replay.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: After TASK-021 is complete, write and verify the guide/report and assess roadmap completion.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.
