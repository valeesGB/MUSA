# RM-003: Prompt-labeled audio generation and automatic coherence assessment

| Field | Value |
| --- | --- |
| ID | RM-003 |
| Status | completed |
| Created | 2026-11-07 |
| Updated | 2026-11-10 |
| Supersedes | none (repurposed in place; permanent task IDs retained) |
| Replaced by | none |
| GitHub tracker | [#56](https://github.com/valeesGB/MUSA/issues/56) |
| Original planning PR | [#66](https://github.com/valeesGB/MUSA/pull/66) |

## Goal and completion criteria

Generate audio from prompts containing specified musical characteristics, use
those characteristics as prompt-derived dataset labels, and automatically assess
whether the resulting audio is coherent with them. Release reproducible labels,
measurements and coherence evidence with per-field coverage and limitations.

- [x] M1: Compatible classifier interfaces and experimental producer verified.
- [x] M2: Original generation protocol and generated-data contracts frozen.
- [x] M3: Resumable generation and measurement/prediction pipeline verified.
- [x] M4: All 48 generation attempts and original audio audited.
- [x] M5: Prompt-derived labels exported and automatic audio–prompt coherence
  assessed. TASK-037 technical integrity and TASK-038 descriptive coherence are complete.
- [x] M6: Versioned prompt-labeled collection, coherence report and reproduction
  guide released through TASK-034.

This 2026-11-09 clarification supersedes earlier classifier-accuracy and technical-
assessment-only completion criteria. Existing technical audit acceptance stands;
it does not complete the new coherence requirement. Human annotation is optional
future work and is not a completion gate.

## Scope and requirements

- Labels originate from exact generation requests: requested role, BPM, timbre
  and duration. Preserve these labels even when evidence contradicts them; attach
  a separate coherence outcome rather than silently relabeling the audio.
- Keep prompt-derived labels, measured attributes, experimental classifier outputs
  and coherence results distinct. Prompt labels require traceable request provenance;
  they do not require independent observations to exist as dataset labels.
- Reuse the current generator, originals, descriptors and CLAP scores. Retain every
  attempt, technical failure, duplicate, unsupported field and coherence mismatch.
- Preserve production Role/Query/Descriptors contracts, source bundle and existing
  label-state history. Add a versioned sidecar/export for prompt labels/coherence;
  do not populate independent-label fields or validation receipts from requests.
- No new model, training, listening collection, regeneration of originals, retrieval comparisons,
  FIGMA or production retrieval integration. TASK-033 remains cancelled; earlier
  RM-001/RM-002 studies and optional listening materials remain preserved.
- TASK-038 implementation and measured coherence are recorded in the
  [experiment](../experiments/2026-11-09-prompt-coherence.md).

## Active path and preserved optional work

TASK-038 and the expanded TASK-034 local release are verified; the remaining
path is scoped PR review → final roadmap integration. Reuse TASK-032/037 integrity validation as a prerequisite; extend
existing reporting rather than building another audit system.

| Work | Disposition for this goal |
| --- | --- |
| TASK-035 listening preparation and annotation/review imports | Completed optional research, preserved outside the active path; no further extension required. |
| Independent classifier accuracy, calibration and validation receipts | Outside completion scope; existing null receipts are compatibility metadata only. |
| Classifier-generated final labels | No additional label-promotion work; requests supply dataset labels and scores supply coherence evidence. |
| Key estimation | Outside active checks because v1 requests no key; retain not_requested metadata. |
| LFER, centroid, RMS and chroma | Optional existing diagnostics; no new extraction, expectations or completion gate. |
| TASK-027 / TASK-033 | Already cancelled; retained historical records, no execution work. |
| TASK-032 / TASK-037 audits | Reusable completed foundation; no duplicate integrity-reporting project. |

TASK-038/#82 owns implementation of this simplification in the new sidecar and
report flow. Preserve existing APIs, historical artifacts and tests; this cleanup
does not call for deleting working code or changing frozen records.

## Label fields and evidence

| Characteristic | Dataset label | Automatic coherence evidence |
| --- | --- | --- |
| Role: bass/drums/keys/lead | Requested role, provenance prompt-derived | Requested-role CLAP score/rank and margin over strongest competitor; retain all scores and ties. Classifier continues to abstain. |
| BPM | Requested BPM, provenance prompt-derived | Estimated BPM deviation from request; direct agreement and half/double-tempo alternatives reported separately. |
| Timbre/instrument | Exact requested timbre text, provenance prompt-derived | Implemented bounded contrast of two frozen timbres per role with the pinned encoder; scores/ranks/margins are relative evidence. |
| Duration | Requested seconds, provenance prompt-derived | Decoded duration and deviation from request. |
| Key | No requested key in v1 | not_requested; current key estimator unsupported. |
| LFER / centroid / RMS / chroma | Measured descriptors, not inherited prompt labels | Descriptive evidence; no invented request-specific expectation. |

A prompt-derived label can have supporting, conflicting or unavailable evidence.
Coherence supports a claim of automatic consistency with the request; classifier
accuracy and independently validated musical correctness remain unassessed.

## Assumptions, proposed defaults, and open questions

- Preserve the [frozen protocol](../evaluation/generated-audio-protocol-v1.md):
  four roles × three BPM values (80/110/140) × two timbres × seeds 42/43,
  48 attempts with ten-second requests, unchanged. TASK-034 adds a separately
  frozen 144-attempt expansion for 192 combined slots, two prompt templates
  and seeds 42–45; original A/42–43 outputs are reused.
- Stable Audio 3 Medium and runtime pins remain owned by
  [TASK-030](../tasks/TASK-030-audio-generation.md) and its design.
- [Technical amendment v1](../evaluation/generated-automatic-assessment-v1.md)
  and [TASK-037 evidence](../experiments/2026-11-09-generated-assessment.md)
  retain their integrity/coverage meaning. TASK-038 adds a separately versioned
  coherence policy without changing frozen historical inputs.
- TASK-038 adopts descriptive deviations, separate half/double targets, exact ties,
  competition ranks and margins, without categorical thresholds.
  See [policy semantics](../design/prompt-coherence-v1.md). No minimum
  collection coherence score is required; mismatches are findings to retain.
- No calibrated CLAP probability or independent accuracy reference is available.
  Bounded two-timbre scores are implemented; they describe relative consistency
  without establishing instrument accuracy.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | M1: Software readiness | TASK-036 | Compatible outputs, complete scores and failure/replay behavior verified. | none |
| 2 | M2: Generation protocol/contracts | TASK-028, TASK-029 | Frozen 48-attempt plan and provenance-bearing contracts verified. | TASK-036 |
| 3 | M3: Generation and analysis | TASK-030, TASK-031 | Resumable generator and immutable measurement/prediction exports verified. | TASK-029, TASK-036 |
| 4 | M4: Collection audit | TASK-032 | Every attempt and original audio reconciled, hashes and groups checked. | TASK-028, TASK-030, TASK-031 |
| 5 | M5: Prompt labels and coherence | [TASK-037](../tasks/TASK-037-generated-classifier-validation.md), [TASK-038](../tasks/TASK-038-prompt-coherence.md) | Completed technical audit plus traceable prompt labels and reproducible per-field coherence evidence for all attempts. | TASK-032, TASK-037 → TASK-038 |
| 6 | M6: Release | [TASK-034](../tasks/TASK-034-synthetic-report.md) | Versioned collection, prompt labels, integrity/coherence reports and exact reproduction/access instructions reconcile. | TASK-032, TASK-037, TASK-038 |

TASK-035's completed blinded preparation remains available for optional future
work; it is not a coherence-assessment dependency. See the [task registry](../tasks/index.md)
for every permanent record and its software/experiment evidence.

## Interfaces and behavior

Structured request/prompt → immutable generation attempt/audio → prompt-derived
label sidecar + measured descriptors/experimental scores → automatic per-field
coherence report → versioned dataset release.

Bind exports to request/sample/attempt identities, audio SHA-256, original protocol,
plan and collection hashes, plus versioned policy and implementation. Keep output
outside the source bundle and large audio outside Git. Failure or missing evidence
is an explicit unavailable check, never a passing check. Preserve unchecked fields
when summarizing; any aggregate must expose its field coverage.

## Validation strategy

1. Retain TASK-032/037 bundle, PCM, measurement-domain and evidence-join checks.
2. TASK-038 verifies request-label provenance, direct/ambiguous tempo comparisons,
   duration deviations, role ranks/margins/ties and unsupported fields with fixtures.
3. Run frozen comparisons over all 192 combined attempts; summarize per requested role,
   tempo, timbre, template and seed, retaining every failure/mismatch and avoiding outcome-selected
   tolerances. Report all scores and numerical deviations alongside any decisions.
4. Verify deterministic replay, source immutability and relevant `uv run pytest`
   tests; record actual observations in dated experiments. No invented pass rates.
5. TASK-034 reproduces prompt-label and coherence counts separately from technical
   yield, automatic classifier decisions and independent validation status.

## Related memory

[Context](../context.md), [decisions](../decisions.md), [status](../status.md),
[task registry](../tasks/index.md), [evaluation](../evaluation/index.md),
[experiments](../experiments/index.md), [generated contracts](../design/generated-contracts-v1.md).

## Progress and next action

TASK-037 [PR #81](https://github.com/valeesGB/MUSA/pull/81) is merged into the
integration branch. [TASK-038 observations](../experiments/2026-11-09-prompt-coherence.md)
reconcile all 48 attempts with prompt-derived labels and available duration/BPM/
role/timbre evidence; original label histories and abstention remain unchanged.
Descriptive reporting uses no thresholds or overall pass. [PR #83](https://github.com/valeesGB/MUSA/pull/83) is merged into the integration branch with user approval.
TASK-034 local release is complete; review and final integration remain pending.
Optional listening/diagnostics remain outside completion scope.

## Change history

- 2026-11-07: Registered original synthetic benchmark planning through PR #66.
- 2026-11-09: Refocused on generated-sample generation/labeling, preserving task
  IDs and cancelling TASK-033 retrieval comparisons. Original protocol frozen.
- 2026-11-09: TASK-037 automatic assessment amendment replaced independent
  acquisition gates; its completed technical evidence remains intact.
- 2026-11-09: User clarifies that prompt characteristics supply dataset labels.
  Repurpose roadmap for automatic audio–prompt coherence, add TASK-038, keep M5
  pending that task and make TASK-034 release depend on it. Earlier scope summaries
  are superseded by this record; historical evidence remains in linked experiments.

- 2026-11-09: User-approved cleanup removes independent-label research and optional
  diagnostics from the active path; TASK-038/#82 owns implementation and timbre-gap resolution.

## Expanded M6 scope — 2026-11-09

TASK-034 now releases 192 planned attempts (48 preserved plus 144 new), using
two frozen equivalent prompt phrasings and seeds 42–45. Original protocol and
collection remain immutable. See TASK-034 for execution and release acceptance.

## M6 acceptance — 2026-11-09

TASK-034 completes the expanded local release: 192/192 usable outputs with
source preservation, complete descriptive evidence and portable replay/relocation.
[Measured evidence](../experiments/2026-11-09-expanded-release.md). [PR #84](https://github.com/valeesGB/MUSA/pull/84) is open/unmerged against the
roadmap branch; final integration remains pending. No audio upload or public redistribution.

## Completion and integration — 2026-11-10

M1–M6 are complete with the linked experiment evidence. All task PRs through
[#84](https://github.com/valeesGB/MUSA/pull/84) are merged into the integration
branch. Final integration into main is authorized by the user and pending the
integration PR. Earlier open-task-PR statements above are historical.
The proposed TASK-039/M7 is cancelled at the user's request and is not a completion
gate. Further automatic evaluation belongs to a separate roadmap; existing release
bytes, prompt labels, abstentions and null validation receipts remain unchanged.

## Main integration confirmed — 2026-11-10

[PR #86](https://github.com/valeesGB/MUSA/pull/86) merged into main; tracker #56 is closed.
M1–M6 are complete. Follow-up automatic-only evaluation belongs to
[RM-004](RM-004-automatic-assessment-validation.md); TASK-039 is cancelled.
