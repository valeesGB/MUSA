# RM-003: Prompt-labeled audio generation and automatic coherence assessment

| Field | Value |
| --- | --- |
| ID | RM-003 |
| Status | active |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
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
- [ ] M5: Prompt-derived labels exported and automatic audio–prompt coherence
  assessed. TASK-037 technical integrity is complete; TASK-038 remains todo.
- [ ] M6: Versioned prompt-labeled collection, coherence report and reproduction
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
- No new model, training, listening collection, regeneration, retrieval comparisons,
  FIGMA or production retrieval integration. TASK-033 remains cancelled; earlier
  RM-001/RM-002 studies and optional listening materials remain preserved.
- This revision authorizes planning and task publication; TASK-038 implementation
  and new coherence measurements are pending.

## Active path and preserved optional work

The remaining path is TASK-038 prompt-label export and coherence checks →
TASK-034 release. Reuse TASK-032/037 integrity validation as a prerequisite; extend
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
| Timbre/instrument | Exact requested timbre text, provenance prompt-derived | Current gap: TASK-038 must assess a bounded checker using the existing encoder; document feasibility and unchecked outcomes explicitly. |
| Duration | Requested seconds, provenance prompt-derived | Decoded duration and deviation from request. |
| Key | No requested key in v1 | not_requested; current key estimator unsupported. |
| LFER / centroid / RMS / chroma | Measured descriptors, not inherited prompt labels | Descriptive evidence; no invented request-specific expectation. |

A prompt-derived label can have supporting, conflicting or unavailable evidence.
Coherence supports a claim of automatic consistency with the request; classifier
accuracy and independently validated musical correctness remain unassessed.

## Assumptions, proposed defaults, and open questions

- Preserve the [frozen protocol](../evaluation/generated-audio-protocol-v1.md):
  four roles × three BPM values (80/110/140) × two timbres × seeds 42/43,
  48 attempts with ten-second requests. No expansion of the collection.
- Stable Audio 3 Medium and runtime pins remain owned by
  [TASK-030](../tasks/TASK-030-audio-generation.md) and its design.
- [Technical amendment v1](../evaluation/generated-automatic-assessment-v1.md)
  and [TASK-037 evidence](../experiments/2026-11-09-generated-assessment.md)
  retain their integrity/coverage meaning. TASK-038 adds a separately versioned
  coherence policy without changing frozen historical inputs.
- TODO in TASK-038: justify duration/BPM tolerances, tempo ambiguity conventions,
  role tie handling and any margin-based outcome rule before aggregation.
  Report descriptive values when a categorical rule is not justified. No minimum
  collection coherence score is required; mismatches are findings to retain.
- No calibrated CLAP probability, automatic timbre verification or independent
  accuracy reference is currently available. TASK-038 owns the timbre gap; a
  proposed checker is not established evidence. Report those limits explicitly.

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
3. Run the frozen comparisons over all 48 attempts; summarize per requested role,
   tempo and timbre, retaining every failure/mismatch and avoiding outcome-selected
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

The [collection run](../experiments/2026-11-09-generated-collection.md) and
[technical assessment](../experiments/2026-11-09-generated-assessment.md) retain
48 usable originals, 192 measurement fields and 144 unresolved existing label
fields; these are technical observations, not newly measured coherence results.
TASK-037 implementation is in [PR #81](https://github.com/valeesGB/MUSA/pull/81),
open/unmerged against `roadmap/rm-003-generated-audio`.

Next: TASK-038 simplification, policy, prompt-label export and coherence implementation
(including timbre-check feasibility), then
TASK-034 release. No human-resource blocker under this scope. Numeric coherence
rules are TODO; do not treat completed technical auditing as M5 completion.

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
