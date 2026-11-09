# Conditional generated-domain presence diagnostic

## State

Historical conditional v3 follow-up proposal. For current RM-003 execution, the
2026-11-09 user instruction removes its external-reference prerequisite: follow
[TASK-037](../tasks/TASK-037-generated-classifier-validation.md) and the
[current classifier design](../design/benchmark-classifiers-v2.md). The original
proposal below is retained, not an active v3-pass or piano/guitar-only gate.

Proposed preparation only after a v3 reference pass. No generation, listener
collection, independent labels or generated-domain validation has occurred.
This is a bounded diagnostic, not TASK-032's full pilot or a production freeze.

## Updated

2026-11-09.

## Related records

[V3 protocol](../../benchmarks/classifier-feasibility-v3/protocol.json),
[v3 experiment](../experiments/2026-11-08-classifier-precision-confirmation.md),
[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[TASK-028](../tasks/TASK-028-synthetic-protocol.md).

## Preconditions and bounded work

Only a model/target that meets v3's complete reference gate can enter this stage.
Carry its numerical threshold forward unchanged; do not select another threshold
using generated outcomes. Preserve every other target and its evidence gaps.

Before generation, identify and freeze generator source/checkpoint hashes, verified
access/license, isolated uv lockfile, inference parameters, audio format, seed list,
prompt list, output validation and failure policy. These are TODO; no generator
is selected merely because it appeared in the roadmap proposal. Do not start a
paid service, install unrelated integrations or assert a working runtime without
evidence. Existing CLAP/Essentia/PANNs weights are not generation resources.

Proposed maximum: 12 fixed attempts per eligible requested target, capped at 24
total, each 12 seconds. Declare seeds/prompts before outputs, include mixtures and
plain instrument requests, and preserve all attempts/errors. Requests only define
experimental conditions. They never establish actual instrument presence, absence
or exclusivity. No retries to fill a successful quota or select pleasing examples.

## Independent reference labels

At least two distinct listeners annotate each valid clip independently, without
seeing generator prompts, requested target, model identities, scores, dispositions
or each other's answers. Ask both piano and guitar presence questions for every
clip so the question set does not reveal the requested target. Use a separate
explicit taxonomy definition and a full-clip playback instruction. Allowed answers:
`present`, `absent`, `uncertain`; missing answers remain unknown. Do not infer other
instruments' absence from these two questions.

Matching clear answers from both listeners form an agreed reference. Disagreement
or any uncertainty requires a third blinded adjudicator; retain original answers.
Unresolved answers remain unknown. A second model, an LLM, repeated answers from
the same listener or the generation prompt cannot substitute for independent
listening. Store pseudonymous rater codes only; never put participant identities
or raw private information in Git.

## Review package and annotation contract

A future package must bind each original output and its audio SHA-256 to a blind
ID, use a frozen randomized order, and keep the ID/prompt/score key in a separate
private analysis manifest. Every generation failure remains in the attempt ledger
but has no fabricated audio or listening annotation. Export all valid outputs for
labeling regardless of classifier scores; score-conditioned labeling would bias
the diagnostic. The package cannot be assembled until actual audio exists.

Illustrative empty response record (a schema example, not collected data):

```json
{
  "schema_version": "generated-presence-diagnostic-1",
  "blind_id": "TODO",
  "audio_sha256": "TODO",
  "rater_code": "TODO",
  "presence": {"piano": null, "guitar": null}
}
```

Import must reject unknown IDs, changed audio hashes, invalid response values,
duplicate rater/clip records and unsupported schema versions. Keep rating coverage,
agreement, adjudication and unknown counts separate from model accuracy.

## Reporting and stop rules

Freeze the exact generated diagnostic protocol before outputs; never reuse v3's
reference results as proof of generated transfer. Report classifier decisions
versus independent known labels, per-target precision/recall, uncertainty, acceptance
coverage, unknown-label coverage, model/generation failures and fixed attempt
counts. No ground truth means no accuracy estimate. Positive-only support cannot
establish absent-class specificity or complete presence-screen performance.

At this budget, even twelve correct positive predictions have a two-sided Wilson
95% precision lower bound around 0.758. This diagnostic therefore cannot meet a
0.80 lower-bound gate at twelve accepted examples per target, and must not be
renamed a production confirmation. Its purpose is to discover transfer failures,
label availability and support requirements for a later predeclared, powered
confirmation. Any additional experiment must use a new version, fresh confirmation
data and explicit scope; no automatic escalation into the full pilot.

## Required resources

- Verified and pinned generation runtime/checkpoint/access: TODO.
- Two independent listeners and an adjudicator for disagreements: TODO.
- Actual generated audio, blinded package and independent annotations: not yet available.

Prepare these resources before claiming generated-domain assessment complete.
