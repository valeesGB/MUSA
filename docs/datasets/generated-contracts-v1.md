# Generated-sample contracts v1

## State

Implemented dataset-side contract, TASK-029. Software verification only; no audio
collection, independent annotation acquisition or classifier validation has occurred.

## Updated

2026-11-09.

## Related records

[TASK-029](../tasks/TASK-029-synthetic-contracts.md),
[frozen protocol](../evaluation/generated-audio-protocol-v1.md),
[models](../../src/musa/generated/models.py),
[verification](../experiments/2026-11-09-generated-contracts.md).

## Boundary and identity

`musa.generated` exports a strict `musa-generated-inventory-1.0.0` inventory,
wrapped in a `musa-generated-envelope-1` checksummed JSON document. Records are
versioned by the inventory contract; breaking component changes require a new
inventory version. Existing FSLD contracts, sidecars and retrieval behavior remain
unchanged. There is no production ingestion adapter.

Identity is `synthetic:<collection-id>:<attempt-id>:<output-index>`. Output indexes
are nonnegative and unique within an attempt. A collection ID identifies an
immutable source collection, not an audio digest. Two source outputs with the same
bytes retain different identities; hashes bind their assets and evidence. Every
asset belongs to a scheduled attempt and its specification family. Derivatives
receive a new output index and retain the original parent and conversion producer.
Paths are relative POSIX paths; absolute paths, drive prefixes, traversal and
symlinks escaping a supplied audio root fail validation.

The validator verifies the frozen protocol/plan receipt and requires all 48 requests
in canonical order with their exact family/intent/seed/duration values. Prompt text
may remain null until TASK-030 pins serialization. The copied plan validator is now
owned by `musa.generated.plan`; the existing plan command delegates to it.

## Records and state

| Record | Contract and authority |
| --- | --- |
| Request | Structured intent and optional exact prompt; never evidence for final labels |
| Attempt/Event | Ordered scheduled → running → usable/generation_failed/decode_failed/interrupted history; execution producer required |
| Audio | Immutable hash/path, decoded dimensions and source duration; technical state independent of semantic disposition |
| Measurements | Existing Descriptors fields, numeric domains, per-field Measurement/Provenance and chroma, with synthetic identity and record ID |
| GeneratedPrediction | Measurement reference, existing Producer, four-role RolePrediction, unsupported KeyEstimate and NativeDiagnostics |
| Annotation | Blinded independent-audio observation, opaque rater ID, method, timestamp, resource-addendum digest and explicit uncertainty |
| Review | Original annotation references, reviewer, policy and resolution/null; original disagreements remain available |
| Label | Field value/null, source/state, evidence, policy, eligibility, reason and superseded label link |
| Disposition | Accepted/uncertain/rejected semantic decision with policy/reason, independent of technical usability |

Completed successes and failures are terminal. Interrupted attempts remain uncertain;
only an explicit recovery event with an idempotency receipt can continue them.
Diagnostic retry events preserve the primary outcome and cannot replace scheduled
attempts or create extra scheduled identities. This schema records recovery claims;
TASK-030 must demonstrate real idempotent behavior. Producer configuration hashes
are checked; generator/checkpoint/license/runtime selection remains TASK-030.
The reused Producer's sample/descriptor manifest hashes identify input inventories;
when a generator has no descriptor inputs, TASK-030 must pin an explicit empty-input
manifest convention rather than fabricate measurements.

BPM is positive finite; LFER is [0,1]; centroid Hz and linear mean RMS are finite
nonnegative with no arbitrary RMS upper bound. Exact Key uses existing normalization
and preserves spelling. Measurement failures preserve successful fields. Predictions
join by measurement ID and audio hash, never position; abstention retains scores,
and failed/unsupported inference retains null scores. Measurements, predictions and
annotations cannot overwrite each other or mutate source audio.

Annotations distinguish known, unknown, ambiguous, multiple, out_of_taxonomy and
disputed observations. Multiple roles use an explicit role list and a null scalar;
optional per-role presence distinguishes explicit negatives from unknown/unselected
roles. A known role remains one of bass/drums/keys/lead. Role lists cannot silently
become scalar labels. Annotation-resource digests and blinding are provenance claims,
not proof of listener competence or actual independence; TASK-035/037 must verify
those resources and procedures before acquisition.

Independent labels require a matching resolved review supported by an original
annotation. Reviews can retain unresolved disputes with null values. Measured
labels must exactly match the named measurement; provisional/silver labels must
match a prediction decision. Provisional/silver labels cannot be eligible as
independent evaluation references. Requests cannot be evidence, and predictions
cannot be annotations or review evidence. Review and label histories are ordered,
nonbranching, same-sample/same-field chains with exactly one current head.
Superseded values remain in the inventory.

Missing labels can be omitted during pipeline construction or exported as explicit
unresolved records. With unavailable annotation resources, export empty annotations,
null semantic labels, `annotation_resources_unavailable`, excluded eligibility and
null prediction validation receipts. Contract validity does not establish M5/M6
acceptance or classifier quality. Resource availability and release-wide field
coverage remain checks for their execution owners.

## Reproducible verification

```sh
uv run python scripts/export_generated_contracts.py
uv run python scripts/validate_generated_plan.py
uv run python scripts/validate_generated_inventory.py tests/fixtures/generated-v1/successful.json
uv run pytest tests/test_generated_contracts.py -q
```

[JSON Schemas](../../schemas/generated-inventory-v1.json) and
[envelope schema](../../schemas/generated-envelope-v1.json) describe structural
contracts. Cross-record, numeric field-dependent and history rules additionally
require the Python validator. [Fixtures](../../tests/fixtures/generated-v1/) are
artificial scheduled/success/independent/failure examples, not real annotations or
licensed audio. Their placeholder audio hashes are intentionally inventory-only.

`export_inventory` validates before atomic replacement; `load_inventory` checks the
canonical JSON digest and revalidates. The checksum detects corruption, not an
adversary replacing both payload and digest. Both helpers take `plan_path` and
optional `audio_root`. The plan lives in its repository layout beside `freeze.json`
with the protocol at its declared relative path. Inventory-only reports explicitly
say audio bytes were not verified. For an actual collection use:

```sh
uv run python scripts/validate_generated_inventory.py path/to/inventory.json --audio-root path/to/collection
```

This hashes every asset, and decodes technically usable assets with SoundFile,
requiring finite nonempty PCM and matching frames/channels/sample rate/duration.
The audio optional dependencies are needed for that mode. Unverified/decode-failed
assets are hash checked without being misreported as usable. No generation,
inference, label acquisition, production promotion or retrieval comparison runs.

The separate [record-bundle format](../design/generated-contracts-v1.md) from
merged PR #75 remains supported. Inventory models live in
`musa.generated.inventory_models`; top-level record model exports follow the
record-bundle API. Use inventory model imports for inventory child records.
