# Generated-sample contracts v1

## State

Implemented software contract for TASK-029. No generated collection or acquired
annotations; fixtures contain placeholder bytes and invented **test-only** observations.

## Updated

2026-11-09.

## Related records

[TASK-029](../tasks/TASK-029-synthetic-contracts.md),
[protocol](../evaluation/generated-audio-protocol-v1.md),
[verification](../experiments/2026-11-09-generated-bundle-contracts.md),
[design index](index.md).

## Identity and layout

`musa.generated` is a standalone Pydantic package; retrieval and screening envelopes
remain unchanged. All records use `schema_version: musa-generated-1.0.0`, a unique
`record_id`, and a discriminating `kind`. JSON uses strict finite numeric domains,
rejects extra fields, and rejects duplicate object keys on bundle import.

A manifest (`musa-generated-bundle-1.0.0`) has `collection_id`, `release_version`,
checksummed `plan` and `protocol` file references, and `records`, an exact mapping
from record ID to `{path, sha256}`. Each record occupies one JSON file. References
are POSIX paths relative to the manifest's directory; absolute paths, traversal,
drive prefixes and symlink escapes are rejected. Referenced audio, policy,
annotation-resource addenda and environment files are also checksummed. Extra
unlisted files are not imported. A copied bundle needs no original absolute root.
The manifest itself can be hashed by its release owner; it cannot self-checksum.

V1 pins TASK-028's frozen protocol/plan hashes. Sample identity is
`synthetic:<collection-id>:<attempt-id>` and never depends on audio content.
All 48 attempts and matching requests must be present, including scheduled rows
and terminal failures. Family membership and structured intent match the plan
exactly. Distinct attempts may share bytes without losing identities. Derivatives
inherit sample/family ownership through their original and have separate record
IDs, hashes, parent links and transformation settings. Group connected duplicate
families during later analysis under the protocol; this importer does not assign splits.

## Record and evidence rules

- `request`: frozen structured intent, optional exact prompt while scheduled,
  unspecified requested key. Neither prompt nor intent supplies label evidence.
- `attempt`: request/family join, current state, ordered event references, pinned
  generator/checkpoint/configuration/environment/license/device once execution begins.
- `event`: timezone-aware timestamp, contiguous sequence, primary transition or
  explicitly linked diagnostic retry, optional checksummed output and failure reason.
  Primary transitions are scheduled → running → usable/generation_failed/
  decode_failed/interrupted_uncertain. Terminal outcomes cannot be silently replayed.
  Diagnostic events link to an earlier event and never replace the primary outcome.
- `audio`: immutable original or separately hashed derived bytes, sample rate,
  channels, positive frame count, consistent duration and finite-PCM verification
  receipt. Usable attempts bind the final primary event's exact output reference.
  The contract validator checks recorded facts and hashes; decoding and checking
  actual PCM remain TASK-030 producer responsibilities.
- `descriptors`: existing Measurement/ChromaMeasurement semantics and domains;
  `estimated_bpm`, LFER [0,1], nonnegative `spectral_centroid_hz` and linear
  `rms_mean` with no artificial upper bound. Per-field errors preserve successful
  siblings. Producer and preprocessing remain explicit; chroma is not a key label.
- `prediction`: existing Producer, RolePrediction, KeyEstimate and native diagnostic
  types, plus exact descriptor/audio references. Four scores retain declared score
  semantics; failures are null/error, abstention has no decision, and validation
  receipts remain nullable. `experimental` is always true. Instrument diagnostics
  remain separate from scalar roles.
- `annotation`: independent audio-only observation, opaque observer/method,
  checksummed resource addendum, timestamp, original response and uncertainty.
  Known scalar values are distinct from multiple/ambiguous/unknown/out-of-taxonomy
  role observations. Multiple roles never extend the four-role scalar vocabulary.
- `review`: original annotation references, reviewer/time, policy, disposition and
  rationale. Originals and disagreements remain present after adjudication.
- `label`: field, value/null, source, state, exact evidence IDs, checksummed policy,
  eligibility/exclusions and consecutive supersession chain. All seven fields
  (role, BPM, key, instrument, LFER, centroid, RMS) require explicit labels for each
  usable original. Unknown fields are records, not omitted columns.

Independent labels require a matching known annotation and an accepted review
that cites it, all bound to the same sample/audio hash. Measurements and predictions
can establish only matching measured or provisional/silver values. Requests cannot
be evidence. Eligible independent-reference fields require independent state;
measurement or experimental labels retain explicit exclusions. Unresolved/failed
values are null. With no annotation resources, semantic labels use unresolved,
source `none`, empty evidence and `annotation_resources_unavailable`. Prediction
abstention cannot establish a role label. Keys use normalized exact Key spelling.

Version 1 has no predecessor; each later label points to the previous version for
the same audio/field. Duplicate versions, branches and dangling history fail import.
Technical usability is independent of accepted/uncertain/rejected semantic
classification. A rejected usable sample remains in the inventory and requires a
review; absence of annotation/review leaves disposition `unassessed`.

## Validation and later owners

```sh
uv run python scripts/validate_generated_contracts.py /path/to/bundle/manifest.json
uv run pytest tests/test_generated.py -q
```

Import validates schemas, frozen-plan coverage, checksums, record identities,
state transitions, audio/evidence/history joins and portable references. It does
not select a generator, generate/decode audio, infer predictions, acquire labels,
verify listener competence, assess musical correctness or ingest production data.
TASK-030/031 own execution; TASK-035/037 own resource approval and independent
validation; TASK-034 owns releases. Hash integrity alone does not validate semantics.
