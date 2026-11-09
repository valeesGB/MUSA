# RM-003: Generation, labeling and validation of artificial audio samples

| Field | Value |
| --- | --- |
| ID | RM-003 |
| Status | active |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Supersedes | none (refocused in place; permanent task IDs retained) |
| Replaced by | none |
| GitHub tracker | [#56](https://github.com/valeesGB/MUSA/issues/56) |
| Original planning PR | [#66](https://github.com/valeesGB/MUSA/pull/66) (recorded merged) |

## Goal and completion criteria

Produce a reproducible collection of artificially generated audio samples with
traceable generation requests, measured attributes, classifier predictions,
automatic technical assessment and versioned field states. Keep the current
compatible MUSA fields so the collection can support later retrieval work.

- [x] M1: Compatible classifier interfaces and experimental producer pass software checks.
- [x] M2: Generation, labeling and generated-sound validation protocol/contracts frozen.
- [x] M3: Resumable generation and measurement/prediction/labeling pipeline verified.
- [x] M4: Fixed-budget generated collection and full attempt ledger audited.
- [x] M5: Automatic technical assessment and full field-state export verified under amendment v1; musical accuracy unassessed.
- [ ] M6: Versioned labeled collection, validation report and reproduction guide published as artifacts.

M1 software readiness is verified in [TASK-036](../tasks/TASK-036-benchmark-classifier-redesign.md); PR #73 merged on 2026-11-09 and issue #69 is closed. Dataset publication means reproducible release
artifacts and documentation; distribution/access decisions must respect the selected
generator and audio licenses. It does not imply uploading large audio into Git.

## Scope and requirements

- Generate artificial samples, measure their properties, export compatible
  classifier outputs, automatically assess the actual audio and existing evidence,
  and export field states with explicit provenance/eligibility under amendment v1.
- Preserve compatible Role/Query/Descriptors and prediction fields: four musical
  roles, BPM, exact key, LFER, centroid and RMS, with native instrument diagnostics
  separate. No new classifier validation campaign on another benchmark.
- Keep requested attributes, measurements, model predictions, independent
  annotations and final label decisions separate. A generation prompt or classifier
  agreement is never reference truth.
- Retrieval ranking, CLAP/BM25/RRF comparisons, FIGMA, engine/CLI integration and
  query-level evaluation are outside this roadmap's completion criteria.
  [TASK-033](../tasks/TASK-033-synthetic-retrieval.md) is cancelled in this scope;
  future retrieval work needs its own plan. Preserve RM-001/RM-002 and their artifacts.
- This revision changes planning only. It starts no generation, inference,
  annotation collection, production relabeling or external publication.

## Label fields and evidence

| Field | Planned source | Final-label rule |
| --- | --- | --- |
| Role: bass/drums/keys/lead | Compatible classifier scores and later independent role annotations | Musical function, not instrument identity. Predictions stay provisional until the frozen generated-sound policy supports a label; ambiguous/multiple/unknown remain explicit. |
| Instrument/timbre text | Native instrument diagnostics or independent descriptions | Keep instrument tags separate from role values; retain source and validation state. |
| BPM | Existing MUSA estimator, plus independent tempo labels where available | Estimated and annotated BPM remain distinct; requested tempo is intent only. |
| Exact key | Independent supported annotation; optional future estimator | Preserve exact Key normalization/spelling. No implemented key fallback; unsupported/missing labels remain null. |
| LFER / centroid Hz / mean RMS | Existing MUSA descriptor extraction | Values, units, preprocessing and failures retained; numerical measurements do not establish perceptual correctness. |

Unknown labels do not make technically usable audio disappear. Release sample-level
and field-level eligibility, coverage and exclusions; distinguish automatic/silver,
independently supported and unresolved labels. Unsupported fields need no fabricated
label to satisfy a generation quota.

## Assumptions, proposed defaults, and open questions

- [Frozen protocol v1](../evaluation/generated-audio-protocol-v1.md): 48 attempts,
  four roles × three tempos × two timbres × two seeds; 10 seconds per attempt.
  The former six-instrument/120-candidate quota is not adopted.
- Generator selected by the user: Stable Audio 3 Medium. [TASK-030](../tasks/TASK-030-audio-generation.md)
  pins source/checkpoint/runtime and verifies access/license plus bounded smoke.
- Compatible classifier/prediction behavior follows the
  [v2 design](https://github.com/valeesGB/MUSA/blob/main/docs/design/benchmark-classifiers-v2.md). M1 checks software behavior,
  not accuracy. New model training or external-reference confirmation is not a
  prerequisite; classifiers are validated against generated sounds later in M5.
- TASK-028 predeclares annotation resources/method, validation sample selection,
  grouped development/confirmation if tuning is used, metrics, numeric acceptance
  rules and explicit insufficient-evidence outcomes. V1 fixes descriptive reporting
  floors and uncertainty rules, with no promotion threshold. Annotation resources
  are deferred to TASK-035/037's pre-acquisition addendum; validation remains pending.
- Independent labels must be established from actual audio. If resources or support
  are insufficient, report unresolved fields and limited conclusions rather than
  replacing them with prompt labels or inherited classifier thresholds.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | M1: Classifier interfaces and software readiness | [TASK-036](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-036-benchmark-classifier-redesign.md) | Compatible prediction fields, schema/replay/failure checks and experimental producer provenance verified; no accuracy claim. | none |
| 2 | M2: Generation/labeling protocol and contracts | [TASK-028](../tasks/TASK-028-synthetic-protocol.md), [TASK-029](../tasks/TASK-029-synthetic-contracts.md) | Attempt budget, field provenance, label states and later generated validation frozen. | TASK-036, TASK-028 |
| 3 | M3: Generation and labeling pipeline | [TASK-030](../tasks/TASK-030-audio-generation.md), [TASK-031](../tasks/TASK-031-audio-screening.md) | Verified generator, resumable ledger, descriptor/prediction exports and label-state handling pass bounded checks. | TASK-029, TASK-036 |
| 4 | M4: Generate and audit samples | [TASK-032](../tasks/TASK-032-synthetic-pilot.md) | Every attempt/audio outcome accounted for, hashes/groups checked and provisional field coverage exported. | TASK-028, TASK-030, TASK-031 |
| 5 | M5: Automatically assess generated audio | [TASK-035](../tasks/TASK-035-listening-preparation.md), [TASK-037](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-037-generated-classifier-validation.md) | Automatic integrity/coverage assessment reconciles all attempts with checksummed evidence, scores, histories and unresolved states; no accuracy claim. | TASK-032, TASK-035, TASK-036 |
| 6 | M6: Release labeled collection and evidence | [TASK-034](../tasks/TASK-034-synthetic-report.md) | Versioned sample/label inventory, validation report and exact reproduction commands reconcile with all attempts. | TASK-032, TASK-037 |

## Interfaces and behavior

Generation specifications → fixed attempt ledger → immutable audio → descriptor
and classifier records → automatic technical assessment → final field-level label
ledger → versioned dataset release.

- Bind every record to authoritative sample identity/audio SHA-256 and versioned
  source/checkpoint/configuration/policy. Keep large audio outside Git.
- Retain compatible fields, units and nullable prediction/validation receipts.
  Native instrument vectors and legacy raw sums remain separate diagnostics.
  Inference failure is null/error, not zero or apparent absence.
- TASK-029 defines source-aware dataset identities and unknown-label states.
  Existing production Sample/Membership contracts require FSLD IDs, proxy/full
  membership and non-null roles. Do not fabricate FSLD IDs or force those contracts
  onto synthetic samples. A standalone compatible dataset/sidecar schema is sufficient
  here; production engine ingestion is deferred to later retrieval work.
- Reuse existing MUSA acoustic computation/configuration where compatible. Keep
  estimated BPM in its measured field, distinct from annotated BPM. Chroma is not
  an independently validated key. No production Query/Response changes are required.
- Save all classifier predictions before validation as explicitly experimental.
  Final labels record value/null, source, review/validation evidence, policy and
  eligibility; preserve superseded provisional values and disagreements.
- Export accepted, uncertain and rejected semantic dispositions and generation/
  decoding/inference failures. Never silently regenerate or replace attempts to
  fill a successful-label quota; distinguish technical usability from semantic fit.

## Validation strategy

1. TASK-036 checks contracts and software with fixtures/bounded smoke. It requires
   no external-reference performance gate and supplies no classifier accuracy claim.
2. TASK-030/031 verify pinned resources, atomic output, interruption/resume,
   cache invalidation, audio/hash joins, native preservation and explicit failures.
3. TASK-032 audits the entire fixed attempt inventory, technically usable audio,
   duplicate/specification groups and provisional field coverage. Include all
   semantic dispositions in later sampling to avoid classifier-selection bias.
4. TASK-035 prepares blinded generated-audio annotation instructions/imports.
   Preparation is not label acquisition or validation; no retrieval result pool is needed.
5. TASK-037 automatically audits existing evidence and exports field states under
   [amendment v1](../evaluation/generated-automatic-assessment-v1.md). Independent
   reference metrics remain unassessed; unsupported fields stay unresolved.
6. If models/thresholds/calibration are fitted, use generated development groups
   only and freeze the final policy before generated confirmation. Report fixed-policy
   assessment when no fitting occurs. Do not use predictions as their own reference.
7. Report sample/field support, known-label/prediction coverage, per-role metrics
   where defined, abstention, uncertainty, failures and attrition. Distinguish
   numerical acoustic measurements from independently validated musical properties.
   No perceived-relevance or retrieval-quality claim is part of this release.
8. TASK-034 reproduces sample/label/validation counts and artifacts, recording
   exact uv commands, environments, hashes, seeds and evidence locations.

## Related memory

[Context](../context.md), [decisions](../decisions.md), [status](../status.md),
[task registry](../tasks/index.md), [design](../design/index.md),
[datasets](../datasets/index.md), [evaluation](../evaluation/index.md),
[experiments](../experiments/index.md), [RM-001](RM-001-multimodal-retrieval.md),
[RM-002](RM-002-audio-language-judges.md).

## Authoritative GitHub plan

Adopted on main through [PR #72](https://github.com/valeesGB/MUSA/pull/72),
merged 2026-11-09. PR #68 remains separate and unmerged.

[Tracker #56](https://github.com/valeesGB/MUSA/issues/56) and milestones M1–M6
use this roadmap. [TASK-036 / #69](https://github.com/valeesGB/MUSA/issues/69) is
the default first task; [TASK-037 / #70](https://github.com/valeesGB/MUSA/issues/70)
owns generated-sound labeling and validation. TASK-027 work remains separately in unmerged PR #68 and has no
active milestone; TASK-033/#63 is closed as not planned. Other execution issues
remain open. Prior experiment artifacts are retained as evidence only.

## Progress and next action

M1 software acceptance is complete (PR #73 merged, #69 closed). TASK-028 protocol
acceptance is complete with [frozen v1](../evaluation/generated-audio-protocol-v1.md)
and its hash receipt; PR #74 merged into `roadmap/rm-003-generated-audio`; #58 is closed.
M2 contracts are implemented in TASK-029/#59; see the [contract specification](../datasets/generated-contracts-v1.md) and [verification](../experiments/2026-11-09-generated-contracts.md). Next: TASK-030/031 pipelines. Generator pinning belongs to TASK-030.
Independent annotation resources are deferred to a pre-acquisition addendum in
TASK-035/037; validation and M5/M6 remain pending. No generation or independent
annotation has occurred. TASK-033 remains cancelled; TASK-034 owns final release.

### TASK-030 progress — 2026-11-09

Stable Audio 3 Medium selected by the user plan; runner/CLI and isolated runtime
implemented with offline resume verification and an FA2 kernel on one A6000.
[Verification](../experiments/2026-11-09-audio-generation.md) records the blocker:
gated checkpoint/configuration access (HTTP 401), with no cached authentication.
TASK-030 remains blocked pending real diagnostic smoke. The primary 48-attempt
bundle is initialized only; no inference or independent labels. PR #75 is merged.

TASK-030 follow-up (2026-11-09): authorized checkpoint access restored; five-request
real smoke, repeated-seed PCM equality, zero-call replay and portable import pass.
TASK-030 accepted; [PR #77](https://github.com/valeesGB/MUSA/pull/77) remains unmerged.
M3 still requires TASK-031; primary 48-attempt collection remains TASK-032.

### TASK-031 acceptance — 2026-11-09

[Verification](../experiments/2026-11-09-generated-analysis.md) records seven focused
and 285 full tests plus real analysis/replay on five diagnostic clips. Descriptor,
experimental score, seven-field label history and review-import software acceptance
complete M3. No independent annotations acquired. TASK-032 full collection is next;
TASK-035/037 retain resource and validation gates. [PR #78](https://github.com/valeesGB/MUSA/pull/78) is open for review, unmerged; #61 remains open.
PR #77 is now merged into the roadmap branch; prior unmerged snapshots above are historical.

### TASK-032 collection acceptance — 2026-11-09

[Collection evidence](../experiments/2026-11-09-generated-collection.md) completes M4:
48 terminal attempts, every usable original analyzed and audited, zero-call generation
replay and unchanged analysis replay. A checksummed read-only bundle archive remains
outside Git. Semantic dispositions remain unassessed; no independent label or
classifier validation is claimed. TASK-035 blinded preparation is complete; see the
[package design](../design/generated-listening-v1.md) and
[verification](../experiments/2026-11-09-listening-preparation.md). Next TASK-037
resource approval/acquisition/validation, then TASK-034 release.
[PR #79](https://github.com/valeesGB/MUSA/pull/79) is open/unmerged against the roadmap branch;
#62 remains open until merge. TASK-035/#65 preparation is recorded complete; its
[PR #80](https://github.com/valeesGB/MUSA/pull/80) is open/unmerged against this branch;
#65 remains open until merge.

### Current scope amendment and M5 acceptance — 2026-11-09

The user-selected [amendment v1](../evaluation/generated-automatic-assessment-v1.md)
supersedes independent acquisition/accuracy gates throughout this roadmap and
M6 release. Earlier resource/acquisition requirements above are historical for
optional future listening work. Existing classifier policies and label contracts
remain unchanged. [TASK-037 evidence](../experiments/2026-11-09-generated-assessment.md)
completes M5 with 48 reconciled attempts; musical accuracy remains unassessed.
Next TASK-034 release; no human resources required. TASK-037 [PR #81](https://github.com/valeesGB/MUSA/pull/81) open/unmerged.
