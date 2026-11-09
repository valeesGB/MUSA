# TASK-037: Label and validate artificially generated samples

| Field | Value |
| --- | --- |
| ID | TASK-037 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | todo |
| Created | 2026-11-09 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-032](TASK-032-synthetic-pilot.md), [TASK-035](TASK-035-listening-preparation.md), [TASK-036](TASK-036-benchmark-classifier-redesign.md) |
| Enables | [TASK-034](TASK-034-synthetic-report.md) |
| GitHub issue | [70](https://github.com/valeesGB/MUSA/issues/70) |
| Milestone | M5 |

## Objective

Obtain independent audio-based labels, validate classifier predictions on generated sounds and finalize versioned sample labels.

## Prerequisites and constraints

Follow the [refocused roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md)
and [classifier design](../design/benchmark-classifiers-v2.md). This task is
unstarted. Current edits change planning only; no experiment or collection starts
here. Compatible MUSA fields remain intact; external-benchmark validation and
retrieval comparison are outside the current deliverable. GitHub wording is not
yet synchronized with these local task records.

## Implementation steps

1. Verify generated audio hashes and frozen sampling/group ownership; use actual audio rather than prompt requests as annotation evidence.
2. Acquire independent annotations under the declared method and review disagreements; retain originals, ambiguous/multiple/unknown labels and every screen disposition.
3. If any fitting/calibration occurs, use generated development groups only and freeze the final policy before confirmation; otherwise assess the fixed candidate.
4. Compare predictions and measured/sample attributes with independent generated labels where supported; report per-role metrics, coverage, uncertainty and errors.
5. Export final per-field labels with provenance, validation state/receipt, eligibility and review history; unknown or insufficiently supported labels remain explicit.

## Deliverables

- Obtain independent audio-based labels, validate classifier predictions on generated sounds and finalize versioned sample labels.
- Versioned artifacts, provenance and reproducible verification evidence for the steps above.

## Acceptance criteria

- [ ] Validate on actual generated sounds; no new other-benchmark classifier validation campaign is required.
- [ ] Acquire independent audio labels with recorded method, provenance, disagreements and coverage; prompts/predictions cannot be their own reference.
- [ ] Preserve compatible contract fields and predeclare support, metrics, grouping and numeric acceptance rules before assessment.
- [ ] Keep any generated development/tuning separate from confirmation and retain all failures/unknown labels.
- [ ] Report classifier and sample-label evidence, support and uncertainty where defined; record insufficient support rather than inventing accuracy.
- [ ] Finalize reproducible label records with value/null, source, silver/independent/unresolved state, evidence/policy and eligibility, ready for TASK-034 release.

## Verification evidence

Not started. Documentation checks are not execution acceptance or measured
validation evidence. Record commands/outcomes in dated experiment notes.

## Blockers and next action

- Blockers: upstream task acceptance and applicable generation/annotation resources remain pending.
- Next action: complete dependencies, then verify generated audio hashes and frozen sampling/group ownership; use actual audio rather than prompt requests as annotation evidence.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[compatible fields](../design/retrieval-contracts-v1.md),
[classifier design](../design/benchmark-classifiers-v2.md),
[experiment index](../experiments/index.md).

## Change history

- 2026-11-09: Registered later generated-sound validation at the user's request;
  removed external-reference validation as a generation prerequisite.
- 2026-11-09: Refocused on artificial-sample generation, labeling and validation;
  current milestone/dependencies replace earlier retrieval-oriented acceptance.
