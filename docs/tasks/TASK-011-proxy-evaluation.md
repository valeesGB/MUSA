# TASK-011: Run and document proxy evaluation

| Field | Value |
| --- | --- |
| ID | TASK-011 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#11](https://github.com/valeesGB/MUSA/issues/11) |
| GitHub milestone | [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) |
| GitHub labels | `roadmap:rm-001`, `area:evaluation` |
| Dependencies | [TASK-009](TASK-009-engine-cli.md), [TASK-010](TASK-010-benchmark-protocol.md) |

## Objective

Run and document proxy evaluation for RM-001 milestone 5.

## Prerequisites and constraints

The linked dependencies have verified acceptance evidence; their GitHub PRs remain
open/unmerged. RM-001 is active; adopted defaults and their evidence remain owned
by the linked design and experiment records.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Validate proxy artifacts and benchmark version.
2. Run all configurations and produce machine-readable outputs and a dated report.
3. Inspect failures and freeze the configuration used for full-library scaling.

## Deliverables

- Validate proxy artifacts and benchmark version.
- Run all configurations and produce machine-readable outputs and a dated report.
- Inspect failures and freeze the configuration used for full-library scaling.

## Acceptance criteria

- [x] Reproducible proxy reports compare A–D and D without BM25 using the frozen protocol.
- [x] Reports include compliance, eligible annotation-based checks, coverage, empty results, failures and separate encoding/retrieval latency.
- [x] Commands, revision, input/artifact versions, parameters and environment are recorded.
- [x] Configuration is frozen for scaling, with uncertainty and annotation limits explicit and no required predetermined improvement.

## Verification evidence

The [proxy experiment](../experiments/2026-11-05-proxy-evaluation.md) records
175 passing tests, frozen benchmark validation, all 400 embedding/descriptor rows,
zero field/extraction failures, 70 reproducible outcomes and 2,450 successful timed
retrieval samples (350 cold, 2,100 warm). The [machine-readable bundle](../experiments/artifacts/proxy-evaluation-v1/summary.json)
retains original-query compliance, conservative annotation eligibility, coverage,
controls and separate latency stages with raw samples and precise denominators.
Revision `09b0deb`, exact command, input hashes/environment, initialization/cache
limits and the [full-scaling freeze](../experiments/artifacts/proxy-evaluation-v1/scaling.json)
are recorded. No independent relevance or musical-validity claim.

## Blockers and next action

- Blockers: none for proxy acceptance; prerequisite PRs remain unmerged.
- Next action: review this task PR, then run TASK-012 with the frozen settings.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Saved implementation plan — 2026-11-05

1. Integrate frozen TASK-010 benchmark and verified TASK-009 engine.
2. Implement reusable proxy/full adapter, original-request metrics, raw latency
   worker protocol and frozen input provenance; test hand-calculated cases.
3. Validate all proxy artifacts and controls; execute exact frozen cold/warm CPU
   protocol with real CLAP, retain machine-readable evidence.
4. Freeze identical full-run settings, document commands/limits and acceptance,
   publish linked PR without merging dependencies.

TASK-009 verified revision remains pending; final evaluation waits for it.

- 2026-11-05: Completed exact frozen real-CLAP proxy evaluation and reusable full runner; acceptance evidence recorded above.

## Pull request review state

[PR #23](https://github.com/valeesGB/MUSA/pull/23) is open against `main`, unmerged,
with `Closes #11`. Issue #11 remains open until merge. Prerequisite PRs #16–22
remain unmerged; this branch includes their verified code. Evidence source
revision remains `09b0deb`; later commits add only evidence and review memory.
