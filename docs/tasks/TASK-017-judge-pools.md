# TASK-017: Audit listening queries and prepare blinded top-5 pools

| Field | Value |
| --- | --- |
| ID | TASK-017 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-016](TASK-016-judge-protocol.md), [TASK-014](TASK-014-human-listening-interface.md) |
| GitHub issue | [#34](https://github.com/valeesGB/MUSA/issues/34) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M2: Evaluation inputs and contracts](https://github.com/valeesGB/MUSA/milestone/7) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation`, `area:data` |

## Retirement — 2026-11-07

RM-002 discontinued; issue closed as not planned because further delivery to
main is cancelled. Completed acceptance evidence is retained in the [preserved task record](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/tasks/TASK-017-judge-pools.md).
The original planning body below is historical; no further execution is planned.

## Historical objective

Create reproducible blinded top-5 pools from audited listening queries and map comparable human observations without leaking retrieval identities. Parent milestone: M2.

## Prerequisites and constraints

Dependencies: [TASK-016](TASK-016-judge-protocol.md), [TASK-014](TASK-014-human-listening-interface.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Planning only as of 2026-11-06; evaluation implementation has not started.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Audit the existing 25-query suite, constraints, trial generation and actual human-session availability; document that TASK-014 currently stores top-1 per system.
2. Freeze query inclusion/splits and generate top-5 results for A, B and D using the unchanged retrieval configuration and library manifests.
3. Deduplicate judge inputs by query/audio identity, preserve rank/system mappings privately, and export opaque presentation IDs plus explicit empty/failure slots.
4. Map human top-1 judgments only to identical query/audio/rubric units; specify additional listening collection if top-5 human coverage is required.

## Deliverables

- An audit note, frozen query/split files, blinded candidate pools and a separate unblinding/rank map.
- Audio/configuration/hash provenance, inclusion/exclusion reports and a human-overlap/availability manifest.

## Acceptance criteria

- [ ] All included queries and top-5 A/B/D outputs are traceable to frozen retrieval settings, canonical audio IDs and verified audio hashes.
- [ ] The audit addresses current top-1 trials, query/constraint validity, duplicate groups, split leakage and absent/corrupt audio.
- [ ] Judge-facing inputs hide system names, ranks, retrieval scores, catalog tags and identifying filenames; the separate map reconstructs every ranking.
- [ ] Pool deduplication preserves all system/rank memberships and explicitly counts short, empty and failed result slots.
- [ ] Human-data availability and exact overlapping query/audio/rubric units are reported; top-1 ratings are never extrapolated to unobserved top-5 items.

## Verification evidence

Not started. Required verification: Regenerate pools twice and compare hashes/mappings; validate split/ID/rank completeness and inspect blinded payloads. Audit human overlap without committing participant information.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: After TASK-016, audit TASK-014 artifacts and plan the top-5 pool export.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.
