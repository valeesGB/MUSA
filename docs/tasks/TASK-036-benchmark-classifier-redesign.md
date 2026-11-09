# TASK-036: Redesign benchmark-aligned classifier interfaces

| Field | Value |
| --- | --- |
| ID | TASK-036 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-08 |
| Updated | 2026-11-09 |
| Dependencies | none |
| Enables | [TASK-028](TASK-028-synthetic-protocol.md), [TASK-031](TASK-031-audio-screening.md), [TASK-037](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/tasks/TASK-037-generated-classifier-validation.md) |
| GitHub issue | [69](https://github.com/valeesGB/MUSA/issues/69) |
| Milestone | M1 |

## Objective

Align classifier interfaces and candidate inference with the current benchmark
fields. Preserve compatible contracts and legacy evidence; separate implementation
readiness from classifier validation, which happens later on generated sounds
in TASK-037. No validation on another benchmark is required here.

## Prerequisites and constraints

Follow the [classifier design](../design/benchmark-classifiers-v2.md) and current
[contracts](../design/retrieval-contracts-v1.md). Keep the four Role values, BPM/
acoustic field names and units, provenance and explicit unknown/error semantics.
This task is unstarted; the present delivery changes planning only.

## Implementation steps

1. Retain compatible prediction fields and document producer/contract mappings;
   keep native instrument diagnostics separate from musical-role outputs.
2. Implement strict schema fixtures and candidate adapter behavior, with exactly
   four named role scores, declared score semantics, nullable decision, abstention,
   failure propagation and nullable validation receipts.
3. Reuse current descriptor outputs; keep unsupported key/role inference explicit.
   Freeze candidate/checkpoint/experimental policy identities without adopting
   failed thresholds or requiring external reference labels/training.
4. Verify replay, cache invalidation, failure isolation, joins and bounded software
   smoke. Hand the experimental producer/interface to TASK-031 and defer accuracy,
   calibration and any learned-head selection to generated-data development/validation.

## Deliverables

- Compatible typed prediction schemas/fixtures and candidate inference adapter.
- Pinned producer/policy provenance, software-check evidence and an explicit
  unvalidated handoff to TASK-031/037.

## Acceptance criteria

- [ ] Match current Role values bass/drums/keys/lead, preserve compatible fields,
  and keep instrument tags/legacy sums separate; no forced instrument-to-role mapping.
- [ ] Verify four named nullable scores, declared finite semantics, decision/status,
  provenance, native preservation and abstention/unsupported/failure cases.
- [ ] Reuse Descriptors units and annotated-before-estimated BPM behavior; no new
  key fallback, Query values, fake IDs or fabricated non-null roles.
- [ ] Permit null validation receipts and clearly unvalidated experimental outputs;
  software success must not promote predictions to independently verified labels.
- [ ] Verify reload/replay, cache invalidation, failure isolation and ledger joins
  using fixtures/bounded smoke, without another benchmark validation campaign.
- [ ] Hand classifier-quality assessment to TASK-037 after generation; no external
  support audit, fresh reference confirmation or trained-head gate blocks generation.

## Verification evidence

Not started. Planning checks do not satisfy implementation acceptance or establish
classifier accuracy. No model/policy is adopted by this task's redesign.

## Blockers and next action

- Blockers: candidate implementation and adapter software checks are pending.
- Next action: implement the compatible prediction interface and experimental
  producer; do not start external-benchmark validation.

## Related files and memory

[Design](../design/benchmark-classifiers-v2.md), [task registry](index.md),
[prior role assessment](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/experiments/2026-11-08-fsld-role-score-validation.md),
[legacy API](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/src/musa/screening/roles.py),
[generated validation](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/tasks/TASK-037-generated-classifier-validation.md).

## Change history

- 2026-11-08: Registered redesign with fresh-reference validation prerequisite.
- 2026-11-09: User removes that prerequisite; retain contract alignment/software
  checks here and move classifier validation to generated sounds in TASK-037.

- 2026-11-09: Former M1b becomes default M1; historical TASK-027 is no longer a prerequisite.
