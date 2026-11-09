# TASK-028: Freeze artificial-sample generation, labeling and validation protocol

| Field | Value |
| --- | --- |
| ID | TASK-028 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | in_progress |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-036](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-036-benchmark-classifier-redesign.md) |
| Enables | [TASK-029](TASK-029-synthetic-contracts.md), [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M2 |
| GitHub issue | [58](https://github.com/valeesGB/MUSA/issues/58) |

## Objective

Freeze the fixed generation budget, compatible label fields and later validation against generated sounds.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). Started after TASK-036 merged through PR #73. The current delivery is a
reviewable protocol proposal; no generation or annotation collection starts here. Compatible MUSA fields remain intact; external-benchmark validation and
retrieval comparison are outside the current deliverable. Issue #58 remains open while protocol decisions are reviewed.

## Implementation steps

1. Define role-intent/tempo/instrument strata, seeds, durations, attempt counts and technical/semantic failure policy before generation.
2. Define requested, measured, predicted, independently annotated and final labels as separate records; freeze field eligibility, unknown/multiple-role and review rules.
3. Predeclare generated-audio annotation resources/method, sampling across all dispositions, group ownership, metrics and numeric support/acceptance rules. Any tuning uses generated development groups only.
4. Freeze dataset/release scope and resources; retrieval queries, rankings and external-benchmark classifier validation are outside this protocol.

## Deliverables

- Freeze the fixed generation budget, compatible label fields and later validation against generated sounds.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [ ] Preserve four Role values, exact key syntax, existing BPM/acoustic units, nullable predictions and provenance; do not redesign compatible fields.
- [ ] Freeze counts/seeds/duration/grouping and record every attempt without replacement quotas.
- [ ] Keep generation intent, predictions, independent audio labels and final decisions separate; unknown/ambiguous labels remain explicit.
- [ ] Schedule validation after generation with independent labels, declared metrics and support rules; no other-benchmark gate or retrieval experiment is required.
- [ ] Define release inventories, field-level coverage and reproducible commands without claiming unsupported musical correctness.

## Verification evidence

[Protocol proposal](../evaluation/generated-audio-protocol-v1.md) and
[48-attempt inventory](../../benchmarks/generated-v1/attempt-plan.json) are drafted.
The user selected the 48-attempt proposal and reported annotation resources as
unconfirmed. [Planning verification](../experiments/2026-11-09-generation-protocol-draft.md)
checks 48 ordered attempts, 12 per role, 24 two-seed families and invalid inventories.
This is planning/software evidence, not generated-data or validation evidence.
[Draft PR #74](https://github.com/valeesGB/MUSA/pull/74) is open and unmerged. Acceptance remains open until the protocol's resource and design gates are resolved.

## Blockers and next action

- TASK-036 prerequisite is met: PR #73 merged and #69 closed on 2026-11-09.
- Open decisions: annotation resources/review method, proposed tempo/timbre/seeds/
  duration, and numerical reporting/uncertainty conventions. No resource is invented.
- Next action: review the concrete proposal, confirm annotation resources and freeze
  the protocol/plan hashes. TASK-030 pins a compatible generator before execution;
  no production generation starts under this draft.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[compatible fields](../design/retrieval-contracts-v1.md),
[classifier design](../design/benchmark-classifiers-v2.md),
[experiment index](../experiments/index.md).

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.

- 2026-11-08: Added TASK-036 classifier-redesign handoff as an explicit dependency;
  schema conformance and musical-function validation remain separate requirements.

- 2026-11-09: Retain compatible fields; classifier accuracy validation moves to
  generated sounds in TASK-037 after generation, with no external-benchmark gate.
- 2026-11-09: Refocused on artificial-sample generation, labeling and validation;
  current milestone/dependencies replace earlier retrieval-oriented acceptance.

- 2026-11-09: Started #58 after PR #73 merge. User selected a 48-attempt proposal; independent annotation resources remain unconfirmed. Draft protocol and explicit attempt inventory prepared.
