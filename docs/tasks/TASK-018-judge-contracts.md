# TASK-018: Define judge adapters, judgment records, and run manifests

| Field | Value |
| --- | --- |
| ID | TASK-018 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-07 |
| Dependencies | [TASK-016](TASK-016-judge-protocol.md) |
| GitHub issue | [#35](https://github.com/valeesGB/MUSA/issues/35) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M2: Evaluation inputs and contracts](https://github.com/valeesGB/MUSA/milestone/7) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation`, `area:contracts` |

## Retirement — 2026-11-07

RM-002 discontinued; issue closed as not planned because further delivery to
main is cancelled. Completed acceptance evidence is retained in the [preserved task record](https://github.com/valeesGB/MUSA/blob/archive/rm-002-research-2026-11-07/docs/tasks/TASK-018-judge-contracts.md).
The original planning body below is historical; no further execution is planned.

## Historical objective

Specify one versioned contract for heterogeneous judge inputs, validated outputs and reproducible execution. Parent milestone: M2.

## Prerequisites and constraints

Dependencies: [TASK-016](TASK-016-judge-protocol.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
Planning only as of 2026-11-06; evaluation implementation has not started.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model versions, sample sizes, budget and thresholds remain TODO until their owning tasks resolve them.

## Implementation steps

1. Define adapter capabilities and request/response schemas for direct audio and caption intermediates, including unsupported criteria.
2. Define judgments with opaque IDs, rubric scores, preference/tie/abstention, evidence/rationale and explicit error states.
3. Define run manifests and stable cache keys binding audio, captions, prompts, rubrics, model revisions and decoding settings; separate unblinding metadata.
4. Specify timeout, retry, resume, provenance, cost/latency and raw-response storage semantics with validation fixtures.

## Deliverables

- A registered contract specification, versioned schemas and valid/invalid fixtures.
- Adapter capability matrix and manifest/cache/resume specification.

## Acceptance criteria

- [ ] Schemas validate requests, judgments and run manifests for all three judge families, including caption provenance.
- [ ] Judgments represent bounded scores, ties, abstentions, unsupported dimensions, malformed responses and provider/input failures without fabricating scores.
- [ ] Manifests bind input/audio hashes, protocol/prompt/rubric hashes, model/provider revision, preprocessing, decoding, environment and seeds where supported.
- [ ] Cache identity and resumable state prevent reuse across changed audio, captions, models or prompts and preserve failed-attempt accounting.
- [ ] Fixtures cover valid output, schema/range errors, missing audio, unsupported capability and blinded/unblinded separation.

## Verification evidence

Not started. Required verification: Validate schema fixtures and trace synthetic requests through each family contract; review cache invalidation and failure-state invariants before adapter implementation.
Record commands, outcomes, dates and links in registered experiment notes for
measured runs. Planning/publication checks do not meet implementation acceptance.

## Blockers and next action

- Blockers: no planning blocker; execution depends on the prerequisites above.
  Human-comparison completion additionally requires usable matched human data;
  resource/access availability must be established before judge runs.
- Next action: After TASK-016, specify schemas and adapter boundaries.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.
