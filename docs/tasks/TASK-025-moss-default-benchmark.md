# TASK-025: Default to simpler MOSS evaluation and benchmark A/B/D on both GPUs

| Field | Value |
| --- | --- |
| ID | TASK-025 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | in_progress |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | TASK-024 |
| GitHub issue | [#52](https://github.com/valeesGB/MUSA/issues/52) |

## Objective

User selects the simpler single-audio relevance task as the operational default,
requests MOSS on both GPUs, and confirms MOSS-derived preference across frozen
retrieval configurations A/B/D. Run an exploratory development/pilot benchmark,
not a validated final study or human comparison.

## Scope and constraints

Based on unmerged PR #51 (`0789952`), preserving #49/#47/#42–#46 prerequisites.
Keep original retrieval, pool and split policies. Assess all150 ranked slots from
ten development/pilot queries; final queries remain quarantined and TASK-021
stays gated. Previous failures remain factual; operational selection does not
turn a diagnostic failure into a reliability go. No paid calls, new human data,
excluded-session access or merge. One agent; two model worker processes.

## Implementation

1. Version v2.1 defaults and explicit device-bound MOSS replicas, one per GPU.
2. Freeze all eligible query/audio units and ranked exclusions; assign units
   deterministically to workers, with ten cross-GPU duplicate checks.
3. Retain single-audio labels; keep system/rank/membership outside model input.
4. Freeze preference rule before inference: maximum strong-match yield over
   fixed ranked slots, then partial-match yield; retain exact ties and coverage.
5. Run both GPUs, verify interrupted/terminal resume and independent raw recount;
   publish per-query/configuration results, device resources and limitations.

## Acceptance criteria

- [x] Simpler/MOSS defaults exposed; explicit legacy plans keep their final gates.
- [x] Both GPU replicas execute with pinned, verified device-specific identities.
- [x] All150 slots and deduplicated requests are accounted for without final leakage.
- [ ] Cross-device consistency and independent aggregation/resume checks complete.
- [ ] Experiment, memory, registries and unmerged PR contain evidence and preference.

## Evidence and next action

Existing pool: development49 + pilot42 unique units, 97 ready ranked memberships,
28 input-limit slots,22 empty slots and3 withheld-overlap slots. Prepare91 ordinary
judgments plus10 cross-device checks. Implementation and focused tests are active;
no new benchmark result yet. Final model preference is exploratory and conditional
on observed eligible outputs, not human musical accuracy.

[Native deployment evidence](../experiments/2026-11-07-moss-default-benchmark.md): both GPU replicas pass one-presentation acceptance with actual device binding and ~17GiB peak allocation.144 judging tests pass. Full101-presentation benchmark running on frozen source425825b.
