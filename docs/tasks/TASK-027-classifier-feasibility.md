# TASK-027: Survey and validate classifier candidates (instrument references and FSLD role assessment)

| Field | Value |
| --- | --- |
| ID | TASK-027 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | none |
| Enables | none (historical evidence only) |
| Milestone | historical former M1; not current execution |
| GitHub issue | [57](https://github.com/valeesGB/MUSA/issues/57) |

Historically published GitHub dependencies: none. Former enables: [TASK-028](https://github.com/valeesGB/MUSA/issues/58), [TASK-031](https://github.com/valeesGB/MUSA/issues/61).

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

## Precision-focused confirmation — 2026-11-08

User approved the next bounded study. [V3 experiment](../experiments/2026-11-08-classifier-precision-confirmation.md)
and [report](../../benchmarks/classifier-feasibility-v3/metrics.md) record fresh
120-positive/120-negative strata for piano/guitar, excluding every prior v2 artist.
Both models complete all 480 references without failures. Protocol committed at
`c5a0775`; both development-only threshold sets and manifest frozen at `de6100d`
before new inference. All v1/v2 artifact hashes remain unchanged.

Essentia piano/guitar and PANNs piano meet the adjusted reference gate; all three
thresholds happen to equal their original F1 values. PANNs guitar abstains because
no development candidate meets the fixed precision/support constraints. Its F1
comparator is descriptive only. The precision policy itself shows no operating-point
improvement. 219 tests pass with two existing warnings; replay, integrity and link
checks pass. No generated-domain target is adopted.

[Strings source/access audit](../datasets/strings-reference-access.md) finds eight
official MedleyDB section recording/artist groups, none accessible in its public
sample; full audio access and adequate independent support remain missing. Other
original targets retain v2 findings. A [bounded generated-domain diagnostic plan](../evaluation/generated-presence-followup.md)
is reviewable, but generation runtime/checkpoint and two independent listeners
remain unavailable in project records. The user was asked for those resources;
no audio generation or fabricated human labels. PR #68 remains open and unmerged.

## Output score alignment — 2026-11-08

User requests summed subclass scores aligned with MUSA. The separate
[adapter and configurable profile](../design/classifier-role-score-sums.md) expose
raw family-proxy scores for bass/drums/keys/lead/vocal and null unsupported fx/other.
It retains native vectors, contributions and five unmapped labels; missing native
labels/invalid scores fail explicitly. No new role classifier, ground truth,
calibration or threshold adoption is implied. Full retrieval defaults are unchanged.

[Verification](../experiments/2026-11-08-classifier-role-score-sums.md): 236 tests
pass (two existing warnings), exact transformation replay for 480 saved Essentia
records, native/prior-artifact preservation, built-wheel JSON loading and link/diff
checks pass. The new mapping and receipt are versioned separately; no v1/v2/v3
artifact is rewritten. Delivery remains PR #68, open and unmerged.

## Semantic role validation — 2026-11-08

User requests role validation beyond summation correctness. The [FSLD assessment](../experiments/2026-11-08-fsld-role-score-validation.md)
freezes the existing mapping and 339 audit-eligible references, separated by uploader/
byte components. Protocol `f138d75`, references/initial implementation `9978285`,
recovery fix `07fe817`, development thresholds `d3ea5e7`, all before the corresponding
inference stages; held-out never fits thresholds.

No tested role meets precision/AP gates: held-out P/R bass 0.227/0.625,
drums 0.571/0.720, keys 0.251/0.977, lead 0.286/1.000. Argmax accuracy is 22.7%.
The original development error cascade is preserved and isolated; corrected native
coverage is 336/339 with three genuine sub-second failures. Score discrimination
fails acceptance separately from inference completeness. Vocal/FX/other gaps remain.

243 tests and deterministic replay pass, with native/source/split integrity and
prior-artifact preservation. Keep sums experimental; no calibrated probabilities,
validated musical-role classifier or production threshold adoption. A future model/
mapping needs new predeclared role data and untouched groups. PR #68 remains open,
unmerged; previous instrument-level results and retrieval defaults remain unchanged.

## Blockers and next action

- The frozen role-sum profile failed role validation; do not adopt its experimental thresholds.
- Future role-aware modeling and short-clip handling require separate predeclared validation.

- Generated-domain suitability remains not yet validated. TASK-028 must retain
  class-specific uncertainty and the missing strings-section reference gap;
  TASK-031 must not adopt diagnostic thresholds as production screening.
- Resolve generator/listener availability for the separately planned bounded diagnostic.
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

- 2026-11-08: V3 confirms three reference-domain pairs on 480 fresh artist-separated clips; PANNs guitar abstains, strings remains insufficient. Generated-domain preparation awaits actual generation/listening resources.

- 2026-11-08: Added user-requested configurable MUSA role-score summation adapter; native evidence retained, role validity unmeasured.

- 2026-11-08: User-requested end-to-end role-adapter verification passes: 236 tests,
  all 480 native column sums exact, CLI failures/overwrite handling and three live
  Essentia audio replays exact. Added repeatable verifier; installed only local musa
  in the isolated screening environment. Role semantics remain unvalidated.

- 2026-11-08: Validated current sums on 339 role-eligible FSLD loops; no role meets acceptance. Retained native failure cascade/recovery and all negative score findings.

## RM-003 redesign handoff — 2026-11-08

The [retrieval-aligned roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
now governs TASK-028–035. This completed assessment and all experiment artifacts
remain unchanged. The next action is TASK-028's capability/label-source scope
freeze or stop, followed by TASK-029's source-aware ingestion design; completing
TASK-027 does not validate the summed role scores or enable the full pilot.

Classifier follow-up is now [TASK-036](TASK-036-benchmark-classifier-redesign.md),
which redesigns the model targets and prediction contract before TASK-028 freeze.
This new work does not reopen or rewrite the completed historical assessment.

## Generated-sound validation correction — 2026-11-09

TASK-036 now owns contract/software readiness only; no new reference validation
is planned. [TASK-037](TASK-037-generated-classifier-validation.md) validates actual
generated sounds later. This supersedes the earlier fresh-reference handoff above,
without changing TASK-027 evidence or reopening its completed assessment.

## Default milestone replaced — 2026-11-09

The user replaces this historical M1 with former M1b/TASK-036 as the default M1.
This assessment remains done and its artifacts stay intact, but it no longer
blocks active tasks or counts toward current RM-003 completion.
