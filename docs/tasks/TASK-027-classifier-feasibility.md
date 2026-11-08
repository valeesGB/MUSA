# TASK-027: Survey and validate classifier candidates

| Field | Value |
| --- | --- |
| ID | TASK-027 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-08 |
| Dependencies | none |
| Enables | [TASK-028](TASK-028-synthetic-protocol.md), [TASK-031](TASK-031-audio-screening.md) |
| Milestone | M1 |
| GitHub issue | [57](https://github.com/valeesGB/MUSA/issues/57) |

GitHub dependencies: none. Enables: [TASK-028](https://github.com/valeesGB/MUSA/issues/58), [TASK-031](https://github.com/valeesGB/MUSA/issues/61).

## Objective

Survey and validate classifier candidates for RM-003 M1. Reassessed in a separate
v2 presence protocol after v1 established that adoption was not yet validated.
No generated-domain screening target is adopted; a no-go is not a capability verdict.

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

## V1 verification evidence (2026-11-07)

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

## Reassessment delivery — 2026-11-08

The user requested continuation on the existing branch/PR, with v1 artifacts
unchanged. [V2 experiment](../experiments/2026-11-08-classifier-presence-feasibility.md)
and [artifacts](../../benchmarks/classifier-feasibility-v2/README.md) own the new
inference audit, paired exploratory duration diagnostics, original score
reassessment and predeclared independent presence assessment. Protocol committed
before new inference; grouped OpenMIC manifests frozen before inference; thresholds
committed separately before each model's untouched held-out pass.

V1's full six-target coverage rule could not pass on IRMAS regardless of classifier
performance. Its held-out scores are inspected and exploratory only. Expanded
threshold candidates expose the organ grid failure; PANNs piano transfer remains
unexplained after preprocessing/replay and bounded duration checks. Presence and
exclusivity are separate; absent predominant labels do not imply acoustic absence.

V2 has 252 development and 250 held-out ten-second references, one per artist,
with >=30 explicit positives and >=30 negatives per covered class/split. Unknown
labels remain unknown; strings sections lack references. See the saved per-class
report for ranking, precision/recall uncertainty, coverage and dispositions.
Both models complete all 502 references without failures. No covered class meets
the full predeclared acceptance gate; strings has insufficient evidence. Useful
piano/guitar ranking does not authorize generated-domain adoption. 204 tests pass
(two existing warnings), deterministic replay, model/v1 checksum checks, changed
Markdown targets and diff checks pass. No prompt labels, generated examples or
full generation/retrieval pilot.

Delivery continues in [PR #68](https://github.com/valeesGB/MUSA/pull/68), open and
unmerged; issue #57 remains open pending review/merge.

## Blockers and next action

- Generated-domain suitability remains not yet validated. TASK-028 must retain
  class-specific uncertainty and the missing strings-section reference gap;
  TASK-031 must not adopt diagnostic thresholds as production screening.
- Obtain independently adjudicated, target-domain presence labels and matched
  strings-section references before adoption. Treat both inspected held-out sets
  as unavailable for future confirmatory tuning; preserve negative findings.
- All later roadmap tasks remain unstarted; do not start the full pilot.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.

- 2026-11-07: Executed bounded independent CPU validation and source survey; completed with explicit no-go, no production-eligible targets.

- 2026-11-08: Continued #57 in PR #68; preserve v1, audit inference and reassess presence under predeclared v2 with new independent references. See the dated experiment for acceptance evidence and limitations.
