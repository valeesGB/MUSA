# TASK-038: Export prompt-derived labels and assess audio coherence

| Field | Value |
| --- | --- |
| ID | TASK-038 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-09 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md), [TASK-037](TASK-037-generated-classifier-validation.md) |
| Enables | [TASK-034](TASK-034-synthetic-report.md) |
| Milestone | M5 |
| GitHub issue | [#82](https://github.com/valeesGB/MUSA/issues/82) |

## Objective

Produce a labeled generated-audio inventory whose labels come from the generation
requests, with separate automatic evidence of audio–prompt coherence. Extend the
completed technical audit into the intended RM-003 deliverable.

## Prerequisites and constraints

Use all 48 frozen attempts and existing original audio, acoustic measurements and
experimental CLAP scores. Read the [roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[technical assessment](../evaluation/generated-automatic-assessment-v1.md) and
[generated contracts](../design/generated-contracts-v1.md). Prompt-derived labels
are valid provenance-bearing dataset labels; they are not independent observations
or classifier decisions. Keep source bundle, protocol, freeze receipt, existing
label history and unconditional role abstention unchanged. Use a separate versioned
export/sidecar rather than inserting request values into independent-label fields.
No human acquisition, new model, training, regeneration or retrieval experiment.
Additional scoring with the existing encoder is permitted only for a bounded,
versioned timbre coherence check. No checker has been adopted or run by this plan.

## Cleanup owned by this issue

- Keep the active execution path to prompt-derived labels → automatic coherence
  checks → release. Retain TASK-035 as completed optional research, outside M5.
- Reuse TASK-032/037 integrity checks and extend existing reporting; avoid a second
  audit implementation or redundant copies of complete evidence histories.
- Remove independent annotation acquisition/review, classifier accuracy/calibration
  and receipt population from new pipeline requirements. Preserve existing code,
  schemas, tests and historical evidence; null receipt fields may remain compatible.
- Do not build classifier-generated final labels: retain prompt labels and separate
  automatic checking evidence, with original role abstention unchanged.
- Exclude key estimation from active checks (no requested key). Make existing
  LFER/centroid/RMS/chroma optional diagnostics, never completion gates or mandatory
  new computation. Keep previously cancelled tasks cancelled.
- Resolve the timbre-check design gap explicitly as described below; never equate
  an unchecked requested characteristic with established coherence.

## Implementation steps

1. Record a versioned coherence policy/amendment bound to the original plan,
   protocol, collection and technical assessment. Define per-field semantics,
   units, coverage, missing/failure states and decision rules before aggregation.
   Numeric tolerances for duration/BPM and any role-margin decision remain TODO;
   justify and record them without choosing them to improve observed pass rates.
2. Export requested role, BPM, timbre and duration as prompt-derived labels,
   retaining exact prompt, request ID, sample/attempt ID, audio hash and provenance.
   Do not invent a requested key: v1 specifies none. Retain labels for failed
   attempts with explicit absent-audio/check-failure states.
3. Compare decoded duration against requested duration. Compare estimated BPM
   against requested BPM using signed/absolute/relative deviation, and report
   half/double-tempo alternatives separately from direct agreement. Missing or
   failed BPM is unchecked/failed, never apparent agreement.
4. For role, retain all four existing CLAP cosine scores and compute requested-role
   score, rank with explicit tie handling, and margin over the strongest competing
   role. Keep the original classifier decision null/abstained. Rank or positive
   margin is relative consistency evidence, not a calibrated probability.
5. Export timbre/instrument as prompt-derived text and assess a bounded coherence
   checker using the existing CLAP encoder. Candidate approach: contrast the two
   frozen timbres within each requested role while holding role wording constant;
   version exact descriptions, alternatives, scoring and tie/failure rules before
   the run. This is a proposal, not an adopted instrument classifier. If feasible,
   implement and report complete scores/ranks/margins as relative evidence. If
   unsupported, record the concrete limitation and unchecked coverage rather than
   claiming full timbre coherence. No new model or training. Keep key not_requested
   metadata and existing acoustic diagnostics optional; add no estimator work.
6. Provide repeatable JSON/Markdown exports with input/policy/implementation hashes,
   per-field results and summaries by requested role, tempo and timbre. Keep all
   attempts, duplicates, contradictions, failures and unchecked characteristics;
   do not hide a field behind an overall pass. Document any aggregate rule and
   its supported-field coverage, with no overall musical-quality claim.
7. Test joins, known agreement/deviation, tempo ambiguity, role ties/mismatch,
   missing evidence, failure, unsupported/unrequested fields and deterministic
   replay/source preservation. Run on the real collection with `uv run`; save
   checksummed artifacts and dated evidence, then update task/roadmap/status.

## Deliverables

- Versioned prompt-derived label sidecar and automatic coherence policy.
- Repeatable report command and checksummed full-collection JSON/Markdown reports.
- Dated experiment record with commands, test results, measured coherence and limits.

## Acceptance criteria

- [ ] New pipeline/report flow implements the cleanup above: no human-label,
  calibration, classifier-label-promotion or duplicate-audit requirement; historical
  code/evidence remain intact and optional diagnostics do not block completion.
- [ ] Every frozen attempt is represented and joins to the exact request/audio;
  prompt labels, measurements, scores and coherence outcomes remain distinct.
- [ ] Duration and BPM comparisons include deviations, coverage and failures;
  direct tempo agreement is separated from half/double-tempo diagnostics.
- [ ] Requested-role scores/ranks/margins include ties and all competing scores;
  no forced classifier label or change to the abstention policy.
- [ ] Timbre checker feasibility is recorded; supported scoring is versioned and
  tested, or a concrete unsupported limitation and unchecked coverage are exported.
  Key stays not_requested; optional descriptors create no acceptance requirement.
  Unchecked fields cannot silently pass.
- [ ] Policy is versioned with explicit numeric rules or explicitly descriptive
  outcomes; no minimum collection pass rate is required for task completion.
- [ ] All 48 attempts reconcile in deterministic checksummed reports; input hashes
  and source immutability verified; relevant tests pass using `uv run pytest`.
- [ ] Report establishes automatic prompt coherence only; independent validation
  receipts remain null and musical/classifier accuracy remains unassessed.

## Verification evidence

Not started. Registration is planning, not execution acceptance or coherence evidence.
Existing [technical assessment](../experiments/2026-11-09-generated-assessment.md)
provides inputs and integrity evidence only.

## Blockers and next action

- Blockers: no execution blocker established; numeric decision rules and timbre
  checker feasibility remain TODO.
- Next action: implement the scoped simplification, version the coherence policy
  and sidecar contract, and resolve timbre-check feasibility before comparisons
  and TASK-034 release.

## Related files and memory

[Task registry](index.md), [context](../context.md), [decisions](../decisions.md),
[experiment index](../experiments/index.md),
[technical report command](../../scripts/report_generated_assessment.py).

## Change history

- 2026-11-09: Registered after the user clarified that request characteristics
  supply dataset labels and automatic assessment must check audio coherence.

- 2026-11-09: User-approved cleanup removes independent-label research and optional
  diagnostics from the active path; TASK-038/#82 owns implementation and timbre-gap resolution.
