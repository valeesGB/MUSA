# Generated automatic assessment amendment v1

## State

Adopted 2026-11-09 by the user-selected #70 implementation plan. Supersedes
independent annotation acquisition and accuracy assessment as RM-003 M5/M6 gates.
The original frozen protocol and receipt remain unchanged.

Current roadmap clarification adds [TASK-038](../tasks/TASK-038-prompt-coherence.md)
prompt-derived labels and coherence assessment before release. This amendment
continues to own technical integrity only; it no longer suffices for full M5/M6.
Original frozen inputs and machine amendment are preserved.

## Updated

2026-11-09.

## Related records

[Original protocol](generated-audio-protocol-v1.md),
[machine amendment](../../benchmarks/generated-v1/automatic-assessment-amendment-v1.json),
[TASK-037](../tasks/TASK-037-generated-classifier-validation.md),
[observations](../experiments/2026-11-09-generated-assessment.md).

## Scope and acceptance

Use the existing collection auditor and bundle validators to assess all 48 attempts,
original audio hashes, decoded PCM, evidence joins, measurement domains, failures,
duplicates and label histories. The machine amendment binds the original protocol,
plan and collected manifest hashes. Completion requires a deterministic checksummed
report reconciling the collection; no minimum score or forced semantic label.

Export technical yield, duration deviations, descriptor coverage/failures, complete
experimental CLAP cosine scores, abstention coverage, duplicate groups, latest
per-field states and evidence histories. Record input, implementation and policy
hashes. Report output lives outside the collection. Repeated reporting must preserve
source manifests, records and audio and reproduce identical output bytes.

Successful acoustic fields remain measurements; role remains unresolved under
unconditional abstention; key and instrument remain unsupported/unresolved.
Independent validation receipts stay null. All reference-dependent accuracy metrics
are `not_assessed` with reason `no_independent_reference`. Requested BPM is intent
only, never an accuracy reference. Musical correctness remains unassessed.

No new model, training, calibration or listening collection. Preserve prepared
listening materials for optional future work; resource approval remains required
if independent annotations are acquired later. Production APIs, contracts and
classifier policy are unchanged. TASK-034 releases the automatically assessed
collection, its unresolved labels and these limits; no human resources are needed
for M5/M6 under this amendment.

## Reproduction

```sh
uv run python scripts/report_generated_assessment.py \
  --bundle data/generated/primary-v1 \
  --output docs/experiments/artifacts/generated-assessment-v1
```

The output directory contains versioned `assessment.json`, concise `assessment.md`
and `checksums.json`. Missing analysis makes `complete` false; corrupt inputs fail
validation. Failures and unresolved fields remain in the report.
