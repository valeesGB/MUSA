# TASK-033: Compare frozen MUSA retrieval ablations

| Field | Value |
| --- | --- |
| ID | TASK-033 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | cancelled |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | none (cancelled scope; former dependencies retained below) |
| Enables | none |
| Milestone | outside current scope |
| GitHub issue | [63](https://github.com/valeesGB/MUSA/issues/63) |

Additional local dependency: [TASK-037](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/tasks/TASK-037-generated-classifier-validation.md); GitHub wording pending sync.

Previously published GitHub dependencies: [TASK-032](https://github.com/valeesGB/MUSA/issues/62). Enables: [TASK-034](https://github.com/valeesGB/MUSA/issues/64).

## Current scope disposition

Cancelled within RM-003 at the user's 2026-11-09 scope refocus. The original
retrieval proposal below is retained as historical planning, not active guidance.
Future retrieval comparison requires a separate plan/task; no replacement ID is
allocated here. TASK-034 now releases dataset/label evidence without this task.

## Objective

Evaluate M5 using the implemented MUSA configurations on one frozen synthetic library with auditable catalog inputs and original requests.

## Prerequisites and constraints

Follow the [redesigned roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[engine contract](../design/engine-cli-v1.md) and [benchmark definitions](../../benchmarks/v1/protocol.md).
This is an unstarted execution task: the redesign changes planning only, not
execution authorization. Detailed settings remain proposed until TASK-028.
Preserve existing studies/artifacts and final-evaluation gates.

## Implementation steps

1. Freeze A/B/C/D/D-no-BM25 adapters from benchmark v1, shared library and retrieval-visible text/metadata; audit optional FIGMA integration separately.
2. Execute prewritten semantic/role/tempo/key/acoustic/combined/constraint-only queries, retaining originals, projections, complete responses, scores, diagnostics and all top-five slots.
3. Recount field/joint compliance, eligible annotation agreement, coverage, empties/failures and separate timing stages from saved artifacts; disclose unavailable semantic labels.

## Deliverables

- Saved A/B/C/D/D-no-BM25 outcomes, common-input manifests and reproducible compliance, label-agreement, coverage, failure and timing summaries; optional FIGMA reported separately.

## Acceptance criteria

- [ ] Use identical library IDs, catalog metadata and original queries for all five ablations; B is all-constraint ID ordering, not lexical retrieval.
- [ ] Preserve frozen CLAP/BM25/RRF60 and full-eligible ranking; retain original/projected constraints, no-text projections, empty slots and failures.
- [ ] Exclude prompts and screening decisions from primary retrieval metadata; disclose empty-text RRF/ID behavior and any separately named audio-only or metadata-assisted diagnostics.
- [ ] Recompute k=1,3,5 requested-slot/returned-item field and joint compliance, eligible conditional agreement, label and slot/query coverage, expected-empty accuracy and failure rates with explicit denominators.
- [ ] Separate same-value filter compliance from independent role/key/semantic correctness; no role silver metric from failed sums and no human-validity/semantic Recall/NDCG claim without suitable labels.
- [ ] Preserve FSLD/defaults/judge gates; optional FIGMA prerequisites cannot block core MUSA results. Record timing and uncertainty under the frozen protocol.

## Verification evidence

Not started. Documentation checks do not satisfy execution acceptance. Record
commands, versions and measured outcomes in dated experiment notes.

## Blockers and next action

- Blockers: TASK-032 fixed-library acceptance and TASK-037 generated-sound validation/limitations are pending. No external-benchmark classifier validation is required.
- Next action: Validate frozen MUSA adapters and shared-input manifests before any retrieval evaluation.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.

- 2026-11-09: Retain compatible fields; classifier accuracy validation moves to
  generated sounds in TASK-037 after generation, with no external-benchmark gate.

- 2026-11-09: Cancelled for the current dataset-focused roadmap; no retrieval implementation was completed or acceptance claimed.
