# TASK-007: Implement strict catalog and acoustic filters

| Field | Value |
| --- | --- |
| ID | TASK-007 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#7](https://github.com/valeesGB/MUSA/issues/7) |
| GitHub milestone | [RM-001 M4: Hybrid engine and CLI](https://github.com/valeesGB/MUSA/milestone/4) |
| GitHub labels | `roadmap:rm-001`, `area:retrieval` |
| Dependencies | [TASK-004](TASK-004-acoustic-descriptors.md) |

## Objective

Implement strict catalog and acoustic filters for RM-001 milestone 4.

## Prerequisites and constraints

TASK-004 acceptance is complete. RM-001 is active; adopted query semantics and
acoustic domains are fixed in their linked design records.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Implement candidate eligibility using contract-defined provenance and missing-value rules.
2. Add acoustic bounds and explicit tempo-option handling.
3. Verify boundaries, missing annotations, impossible requests and diagnostics.

## Deliverables

- Implement candidate eligibility using contract-defined provenance and missing-value rules.
- Add acoustic bounds and explicit tempo-option handling.
- Verify boundaries, missing annotations, impossible requests and diagnostics.

## Acceptance criteria

- [x] Role, BPM, exact-key and acoustic constraints obey the adopted query contract without silent relaxation.
- [x] Missing values, inclusive/exclusive boundaries, invalid inputs and impossible requests have verified behavior and diagnostics.
- [x] Annotated versus estimated BPM selection preserves provenance.
- [x] Optional half/double-tempo matching is explicit and tested separately from default matching.

## Delivery

[PR #29](https://github.com/valeesGB/MUSA/pull/29) is open for review in the
RM-001 review stack against `issue-6-dense-retrieval`, unmerged, with `Closes #7`.
Issue #7 remains open until merge. Implementation commit: `06d9ecc`.

## Verification evidence

All four criteria are verified by 20 focused tests and the 147-test full suite.
Read-only proxy checks cover 400 candidates, independent diagnostics, impossible
constraints and input-order invariance. See [recorded evidence](../experiments/2026-11-05-strict-filters.md).

## Blockers and next action

- Blockers: none; prerequisite TASK-004 acceptance is complete.
- Next action: review the linked pull request; integrate filtering before ranking in TASK-008/009.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Detailed resolution plan — 2026-11-05

1. Add a reusable `filter_candidates` API over validated Query, Sample and optional
   Descriptors records, requiring explicit proxy/full catalog selection. Validate
   duplicate IDs, descriptor identity/hash alignment and all input domains.
2. Evaluate every requested field independently for every selected membership;
   retain per-candidate observations and aggregate pass/fail/missing counts.
   Preserve label and descriptor provenance; prefer annotated BPM regardless of
   evaluation eligibility. Return every eligible candidate for downstream ranking.
3. Use adopted Tempo matching and exact normalized keys, inclusive bounds, explicit
   half/double opt-in, and strict missing exclusions only on requested fields.
   Sort by canonical ID, preserve failure reasons, and never relax impossible queries.
4. Verify synthetic boundary/missing/invalid/role-disagreement cases and real proxy
   descriptors read-only, run the complete test suite, record commands and limits
   in a dated registered experiment, then commit/push and open a linked PR.
