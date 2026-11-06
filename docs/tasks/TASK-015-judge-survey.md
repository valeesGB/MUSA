# TASK-015: Survey local, hosted, and caption-based judge approaches

| Field | Value |
| --- | --- |
| ID | TASK-015 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | none |
| GitHub issue | [#32](https://github.com/valeesGB/MUSA/issues/32) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M1: Evidence and protocol](https://github.com/valeesGB/MUSA/milestone/6) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation`, `documentation` |

## Objective

Produce a traceable comparison and justified shortlist of judge approaches for music-loop retrieval, covering all three execution families. Parent milestone: M1.

## Prerequisites and constraints

Dependencies: none. Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Survey completed on 2026-11-06; pilot recommendations are not measured adoption.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Extend the seed literature notes with primary papers, model cards and official API documentation; distinguish speech, caption and music evidence.
2. Compare direct-audio local models, hosted audio models and audio-caption-to-text judges on input support, reproducibility, resources, licensing/access and expected cost.
3. Recommend a pilot shortlist and record exclusions, uncertainty and dated availability checks without adopting a final judge.

## Deliverables

- Registered source summaries and a comparison matrix in docs/literature/ and docs/evaluation/.
- A shortlist with model/provider identifiers, proposed versions, hardware/access needs and estimated budget assumptions.

## Acceptance criteria

- [x] The survey covers local direct-audio, hosted direct-audio and caption-based text judging with verified primary links.
- [x] The matrix records music/non-speech support evidence, input limits, version pinning, licensing/access, hardware and cost assumptions for each candidate.
- [x] A justified pilot shortlist and explicit exclusions are documented; missing evidence is marked TODO rather than inferred as validation.
- [x] Source notes are registered and separate published findings from proposed MUSA use and unmeasured performance.

## Verification evidence

Completed source audit: [matrix](../evaluation/judge-survey-v1.md) and three registered family notes. All primary links, exact known revisions, limits, licenses and unresolved claims reviewed; `git diff --check` passed. Baseline `uv run pytest -q`: 181 passed. No inference was run. Required verification: Read every cited primary source and check metadata/links; audit family coverage and the shortlist against the comparison matrix. Record access dates and unresolved claims.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: Read the four seed source notes, then create the comparative survey.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.

## Delivery

Dedicated branch `issue-32-judge-survey`; [PR #42](https://github.com/valeesGB/MUSA/pull/42) is open for review against main, unmerged. Issue remains open until merge.
