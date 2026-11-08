# RM-003: Synthetic audio benchmark with automatic label screening

| Field | Value |
| --- | --- |
| ID | RM-003 |
| Status | active |
| Created | 2026-11-07 |
| Updated | 2026-11-08 |
| Supersedes | none |
| Replaced by | none |
| GitHub tracker | [#56](https://github.com/valeesGB/MUSA/issues/56) |
| Documentation PR | [PR #66](https://github.com/valeesGB/MUSA/pull/66) (merged; main base `7f761fb`) |

## Goal and completion criteria

Evaluate MUSA retrieval using generated audio, pretrained music classifiers and
acoustic measurements. Start with automatic silver labels and prepare independent
human listening validation for later. All six milestones require evidence;
M6 completes preparation only and never establishes human-validated labels.

- [x] M1: Independent reference evidence identifies eligible classes or records an explicit no-go.
- [ ] M2: Protocol is frozen before outcomes and versioned provenance/state fixtures validate.
- [ ] M3: Pinned generation and screening pass bounded smoke, resume, cache and failure checks.
- [ ] M4: Every fixed-budget attempt and screening disposition is exported and audited.
- [ ] M5: Common-input comparisons and automatic-phase summaries reproduce from saved artifacts with limitations.
- [ ] M6: Blinded stratified package, instructions and annotation import fixtures are complete; no human validation is implied.

## Scope and requirements

- Original planning delivery: published the draft, nine todo tasks and matching
  GitHub organization, without downloads/inference. The subsequent issue #57
  execution authorizes bounded TASK-027 validation only; see progress below.
- Planned execution: feasibility, frozen protocol/contracts, resumable generation,
  screening, fixed pilot, A/B/D and standalone FIGMA comparison, reporting and
  blinded listening preparation. M1 is now complete via no-go; later execution
  acceptance remains unchecked.
- Preserve existing FSLD artifacts, retrieval defaults, previous judge evidence
  and final-evaluation gates. This roadmap neither replaces RM-001/RM-002 nor
  lifts TASK-021 restrictions. Genre and mood remain exploratory; exact key,
  instrument exclusivity and seamless loopability are not certified.

## Assumptions, proposed defaults, and open questions

All settings below are proposals until TASK-028 freezes them after feasibility:

- Pilot: 120 candidates = six instruments × two requested tempos × ten seeds;
  12-second clips. Instruments: piano, guitar, bass, drums, strings, synthesizer,
  conditional on supported classes and independent classifier performance.
- Requested tempos: 90 and 120 BPM; allow unknown estimates and explicitly
  handle half/double-time ambiguity. Tolerances: TODO in TASK-028.
- Generator: Stable Audio 3 Medium, subject to local compatibility. Source,
  checkpoint identity, availability, access, license and runtime: TODO; these
  are not verified product capabilities. Document any replacement before batches.
- Screening candidates: Essentia instrument tagging, PANNs cross-check where
  vocabularies overlap, and existing librosa descriptors. Supported classes,
  reference availability, licensing, thresholds and runtime: TODO in TASK-027.
- Derive class-specific thresholds from independent development references and
  check on held-out references. Agreement between classifiers alone is not
  correctness; retain negative feasibility findings and an explicit no-go path.
- TODO in TASK-028: finalize generation matrix, independent reference splits,
  screening thresholds, acoustic tolerances, queries, metrics and failure policy
  before evaluation outcomes. Freeze changes as new versions, never tune on results.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | M1: Classifier feasibility | [TASK-027](../tasks/TASK-027-classifier-feasibility.md) | Independent reference evidence identifies eligible classes or records an explicit no-go. |  |
| 2 | M2: Frozen protocol and contracts | [TASK-028](../tasks/TASK-028-synthetic-protocol.md), [TASK-029](../tasks/TASK-029-synthetic-contracts.md) | Protocol is frozen before outcomes and versioned provenance/state fixtures validate. | TASK-027, TASK-028 |
| 3 | M3: Reproducible pipeline | [TASK-030](../tasks/TASK-030-audio-generation.md), [TASK-031](../tasks/TASK-031-audio-screening.md) | Pinned generation and screening pass bounded smoke, resume, cache and failure checks. | TASK-027, TASK-029 |
| 4 | M4: Screened pilot dataset | [TASK-032](../tasks/TASK-032-synthetic-pilot.md) | Every fixed-budget attempt and screening disposition is exported and audited. | TASK-028, TASK-030, TASK-031 |
| 5 | M5: Retrieval evaluation and reporting | [TASK-033](../tasks/TASK-033-synthetic-retrieval.md), [TASK-034](../tasks/TASK-034-synthetic-report.md) | Common-input comparisons and automatic-phase summaries reproduce from saved artifacts with limitations. | TASK-032, TASK-033 |
| 6 | M6: Listening preparation | [TASK-035](../tasks/TASK-035-listening-preparation.md) | Blinded stratified package, instructions and annotation import fixtures are complete; no human validation is implied. | TASK-032 |

## Interfaces and behavior

- Keep requested labels, acoustic measurements, classifier-supported silver
  labels and future human annotations separate, with complete scores and
  provenance. Classifier scores are not assumed calibrated probabilities.
- Classifier inputs are prompt-blind. Primary retrieval uses audio-derived
  inputs, excluding generation prompts and screening labels. Any metadata-assisted
  A/B/D comparison must be separate, disclose all supplied metadata, and define
  what B can do without label leakage in TASK-028; no hidden synthetic tags.
- Reuse [MUSA acoustic extraction](../design/acoustic-descriptors-v1.md).
  Numerical compliance measures estimates, not independent musical correctness.
- Version specifications, candidate manifests, classifier outputs, measurements,
  screening and future annotation records. Preserve full scores, hashes, seeds,
  model/source/runtime identities, timestamps and every attempt/error.
- Group related specification families and derived clips within one split;
  keep independent references separate from generated evaluation data. Write
  query paraphrases before observing retrieval outcomes.
- Preserve unknown labels, failed attempts and fixed top-five slots. Export
  accepted, uncertain and rejected clips; no silent replacement to meet quotas.
  Report known-label coverage beside conditional silver-label precision@5,
  numeric acoustic compliance, class balance, selection bias and attrition.
- Keep large audio outside Git; record immutable inventories and artifact locations.
  Pin generation in an isolated locked uv environment and verify bounded smoke,
  interruption/resume, cache invalidation and explicit failures before the pilot.

## Validation strategy

TASK-027 validates classifier feasibility on independently labeled references,
not on generator requests. TASK-028 predeclares all rules; TASK-029 validates
provenance and unknown/error fixtures. TASK-030/031 own real smoke, resume and
cache/failure evidence. TASK-032 audits the full fixed attempt ledger. TASK-033/034
reproduce retrieval summaries from saved artifacts, retaining conditional metrics
and coverage. TASK-035 checks blinding, stratification and annotation imports
without collecting participants. Store measured evidence in dated experiment
notes and register later source/specification records in their owning indexes.

## Related memory

[Context](../context.md), [decisions](../decisions.md), [status](../status.md),
[roadmap registry](index.md), [task registry](../tasks/index.md),
[datasets](../datasets/index.md), [evaluation](../evaluation/index.md),
[literature](../literature/index.md), [experiments](../experiments/index.md).
Existing [retrieval roadmap](RM-001-multimodal-retrieval.md) and
[judge roadmap](RM-002-audio-language-judges.md) retain their scope and evidence.

## Publication base and future implementation prerequisites

Documentation branch `docs/rm-003-synthetic-benchmark` starts from main `29add68`,
not the working implementation branch. It has no prerequisite implementation PR.
The inspected source checkout was `task-026-figma-retrieval` at `839508d`.
Future reuse of standalone FIGMA may need [PR #55](https://github.com/valeesGB/MUSA/pull/55)
and its unmerged #53/#51/#49/#47/#42–#46 chain. Those changes and their judge
evidence remain untouched; audit integration before TASK-033. TASK-023–026 IDs
are already allocated on those branches and must never be reused.

## GitHub organization

Use `roadmap:rm-003` on all ten issues, `epic` on the tracker, and existing
relevant area labels. Six open milestones have no due dates. All issues remain
open and unassigned; the tracker has no milestone. Planning PR references issues
without closing implementation work. 

- [M1: Classifier feasibility](https://github.com/valeesGB/MUSA/milestone/11) — [TASK-027 / #57](https://github.com/valeesGB/MUSA/issues/57)
- [M2: Frozen protocol and contracts](https://github.com/valeesGB/MUSA/milestone/12) — [TASK-028 / #58](https://github.com/valeesGB/MUSA/issues/58), [TASK-029 / #59](https://github.com/valeesGB/MUSA/issues/59)
- [M3: Reproducible pipeline](https://github.com/valeesGB/MUSA/milestone/13) — [TASK-030 / #60](https://github.com/valeesGB/MUSA/issues/60), [TASK-031 / #61](https://github.com/valeesGB/MUSA/issues/61)
- [M4: Screened pilot dataset](https://github.com/valeesGB/MUSA/milestone/14) — [TASK-032 / #62](https://github.com/valeesGB/MUSA/issues/62)
- [M5: Retrieval evaluation and reporting](https://github.com/valeesGB/MUSA/milestone/15) — [TASK-033 / #63](https://github.com/valeesGB/MUSA/issues/63), [TASK-034 / #64](https://github.com/valeesGB/MUSA/issues/64)
- [M6: Listening preparation](https://github.com/valeesGB/MUSA/milestone/16) — [TASK-035 / #65](https://github.com/valeesGB/MUSA/issues/65)

## Progress and next action

- 2026-11-07 execution: user requested TASK-027/#57. M1 is complete via explicit
  **no-go**, with [independent reference metrics and source surveys](../experiments/2026-11-07-classifier-feasibility.md).
  Delivery: [PR #68](https://github.com/valeesGB/MUSA/pull/68) (open for review, unmerged).
  No production target is eligible. RM-003 is active for this bounded feasibility
  work only; TASK-028–035 remain todo. The planning-only delivery limits above
  describe the earlier PR, superseded for TASK-027 downloads/inference only.
- Next gate: TASK-028 must record a stop or a new feasibility plan covering missing
  targets and appropriate independent labels; no validated six-target freeze or
  pilot is enabled. Existing protocols/results and judge gates are preserved.

- Planning evidence (2026-11-07): unique IDs, registries, acyclic reciprocal
  dependencies, local Markdown targets and exact local/GitHub task deliverables
  and acceptance checklists verified. GitHub readback: ten open unassigned issues,
  correct labels, nine task assignments across six open milestones, no due dates,
  tracker without milestone. `git diff --check` passes. Published documentation
  readback is part of final delivery verification. No implementation evidence.
- Current blockers: TASK-027 records no-go for adopting screening; reference
  coverage/label semantics must be addressed before TASK-028 can freeze an
  executable screen. Generator compatibility remains unknown; no technical go.
- Next action: TASK-028 must address the feasibility decision above; retain
  TASK-027 artifacts and do not treat diagnostic thresholds as production settings.

## Change history

- 2026-11-07: Created draft and nine todo tasks; technical settings remain proposed.

- 2026-11-07: M1 completed via independent-reference no-go; eight later tasks remain todo.

## Classifier reassessment — 2026-11-08

The user continues TASK-027 in [PR #68](https://github.com/valeesGB/MUSA/pull/68),
open and unmerged. Its [v2 assessment](../experiments/2026-11-08-classifier-presence-feasibility.md)
supersedes reading v1 no-go as evidence of classifier incapability: IRMAS could
never meet full six-target reference coverage. Preserve v1 bytes and negative
findings. V2 audits inference, uses separate presence/absence/unknown annotations,
artist/recording-separated references, development-only expanded thresholds and
class-specific uncertainty/acceptance. Strings sections remain uncovered, with
no substitutions. Both versions' held-out scores are now inspected.

M1 is an assessment gate, not production screening adoption. TASK-028–035 remain
todo; no generated-domain screen or full generation/retrieval pilot is enabled.
Next: independently adjudicated target-domain references and strings-section
coverage, or an explicit scoped stop. The task/experiment own detailed evidence.

## Precision-focused confirmation — 2026-11-08

[TASK-027 v3](../experiments/2026-11-08-classifier-precision-confirmation.md) confirms
Essentia piano/guitar and PANNs piano on fresh reference strata; PANNs guitar abstains
at development. These are reference-domain results at standardized prevalence, not
production or generated-domain adoption. The three fitted thresholds equal v2 F1;
no policy improvement is claimed. Prior artifacts and negative evidence remain.
The strings access audit identifies actual section metadata but insufficient accessible
independent audio; no substitution or full six-target go. A separate bounded
generated-domain diagnostic plan is prepared; generator/listener resources are
pending. No full pilot is enabled; TASK-028–035 remain todo. Delivery continues
in PR #68, open and unmerged.

## Classifier output alignment — 2026-11-08

TASK-027 now includes the user-requested [role-score sum adapter](../design/classifier-role-score-sums.md).
It is a configurable postprocessing layer, with role/instrument semantics explicit
and all prior native artifacts unchanged. Summed scores are not probabilities or
validated role decisions; new role thresholds need separate evidence. Production
screening/TASK-031, the six-target gate and full pilot remain unstarted. Delivery
continues in PR #68, open and unmerged.

## FSLD role-score assessment — 2026-11-08

The user-requested [semantic role validation](../experiments/2026-11-08-fsld-role-score-validation.md)
does not support the current family-sum mapping: all four tested roles fail the
predeclared precision/AP gates on uploader-separated FSLD references. Retain the
numerical adapter and prior instrument findings, but adopt no role threshold or
retrieval change. Native failure cascade/recovery and remaining short-clip failures
are disclosed separately from score discrimination. Vocal/FX/other gaps remain.
Future role-aware modeling needs new predeclared data/untouched groups. PR #68
remains open and unmerged; the full pilot remains disabled.
