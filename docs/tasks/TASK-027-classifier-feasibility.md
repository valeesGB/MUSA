# TASK-027: Survey and validate classifier candidates

| Field | Value |
| --- | --- |
| ID | TASK-027 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | none |
| Enables | [TASK-028](TASK-028-synthetic-protocol.md), [TASK-031](TASK-031-audio-screening.md) |
| Milestone | M1 |
| GitHub issue | [57](https://github.com/valeesGB/MUSA/issues/57) |

GitHub dependencies: none. Enables: [TASK-028](https://github.com/valeesGB/MUSA/issues/58), [TASK-031](https://github.com/valeesGB/MUSA/issues/61).

## Objective

Survey and validate classifier candidates for RM-003 M1. Completed via the explicit
no-go path on independent human-labeled references; no screening target is adopted.

Tracker: [RM-003](https://github.com/valeesGB/MUSA/issues/56).

## Prerequisites and constraints

Follow the [roadmap safeguards](../roadmaps/RM-003-synthetic-audio-benchmark.md#interfaces-and-behavior).
The user requested execution of issue #57 on 2026-11-07, authorizing the bounded
reference/model downloads and inference recorded here. The original planning-only
restriction is superseded for TASK-027 only. No generation, retrieval experiments
or participant collection were performed. Technical defaults remain proposed;
TASK-028 must address the recorded no-go before adopting any screening protocol.

## Implementation steps

1. Verify official sources and reference provenance; register source notes in the literature index.
2. Run bounded reference validation only during later authorized execution; preserve all predictions and failures.
3. Publish class eligibility and limitations before protocol selection.

## Deliverables

- Source-verified Essentia instrument-tagging and PANNs survey with vocabularies, mappings, licenses, runtime and short-clip limitations.
- Independent labeled development and held-out reference manifests, per-class precision/recall and coverage, with eligible classes or an explicit no-go.

## Acceptance criteria

- [x] Assess supported classes and mappings against independently labeled reference audio; generation prompts are not reference labels.
- [x] Record per-class precision/recall, coverage, runtime, licensing and short-clip limitations on separate development and held-out references.
- [x] Preserve negative findings and identify eligible classes or record no-go without silently replacing unsupported targets.

## Verification evidence

[Dated experiment](../experiments/2026-11-07-classifier-feasibility.md),
[source surveys](../literature/index.md), [reference specification](../datasets/irmas-feasibility.md)
and [committed artifact bundle](../../benchmarks/classifier-feasibility-v1/README.md)
satisfy the three criteria through the permitted explicit no-go:

1. Eleven supported pitched-reference classes mapped exactly; all six proposed
   targets audited, with unsupported reference semantics and target gaps explicit.
2. Separate 55-clip development/31-recording held-out manifests; complete native
   scores for both models; per-class precision/recall, prediction coverage and
   success/failure denominators; measured CPU runtime and surveyed licenses/limits.
3. Negative findings retained: insufficient held-out support, reference-domain
   mismatch, missing targets and zero held-out piano/organ recall. No eligible
   production targets; no silent replacements or generated pilot.

Protocol committed before inference at `a2b7386`; official Part1/checkpoint MD5s,
selected source CRC/SHA-256 and zero cross-split byte duplicates verified.
Both models completed 86/86 predictions without failures. Final verification:
193 tests pass (two existing warnings), deterministic offline summary/report replay,
model-hash checks, local Markdown targets and `git diff --check` pass.

Delivery: [PR #68](https://github.com/valeesGB/MUSA/pull/68) is open for review against main, unmerged.
Issue #57 stays open until merge.

## Blockers and next action

- TASK-027 acceptance is complete via no-go; no implementation blocker remains here.
- Downstream screening is not validated. TASK-028 must explicitly stop or plan a
  new reference-coverage/acceptance version; TASK-031 must not adopt these diagnostic
  thresholds. Remaining roadmap tasks are unstarted.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.

- 2026-11-07: Executed bounded independent CPU validation and source survey; completed with explicit no-go, no production-eligible targets.
