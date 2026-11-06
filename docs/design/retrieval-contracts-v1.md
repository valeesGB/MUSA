# Retrieval contracts v1

## State

Confirmed interface, schema `1.0.0`, implemented in
[`musa.retrieval.contracts`](../../src/musa/retrieval/contracts/__init__.py).
CPU descriptor extraction is implemented in [acoustic descriptors v1](acoustic-descriptors-v1.md); ranking and retrieval CLI remain subsequent tasks.

## Updated

2026-11-05.

## Related records

[Design index](index.md), [TASK-003](../tasks/TASK-003-retrieval-contracts.md),
[decisions](../decisions.md), [verification](../experiments/2026-11-05-retrieval-contracts.md),
[audit provenance](../experiments/2026-11-05-fsld-catalog-audit.md).

## Query and matching semantics

`Query` accepts optional English `text`, role (`bass`, `drums`, `keys`, `lead`),
`bpm` (`target`, `tolerance`, `half_double`), exact `key`, `lfer`,
`spectral_centroid_hz`, `rms_mean`, and `top_k`. English is a declared interface
language (`language=en`); there is no automatic language detection. Trim text;
require nonblank text or at least one constraint. Constraint-only requests are valid.

Defaults: `top_k=5`, relative BPM tolerance `0.04`, half/double disabled.
`preferred_bpm` selects annotated BPM before estimated BPM, independently of
annotation evaluation eligibility. Positive BPM and integer top_k are required;
tolerance is inclusive `[0,1]`. `Tempo.matching_multiplier` compares candidate BPM
multiplied by `1`, then (when enabled) `0.5`, then `2`, to the inclusive interval
`target * (1 ± tolerance)`. This order prefers native tempo if several match.

Keys trim surrounding whitespace and normalize tonic/mode case (` f#M ` → `F#m`).
Only A–G, optional `#`/`b`, optional minor `m` are supported. Sharp/flat spelling
is preserved: `C#` and `Db` are distinct exact constraints. No enharmonic matching.
Acoustic bounds have inclusive `lower`/`upper`; require at least one endpoint and
lower ≤ upper. LFER is `[0,1]`; centroid (Hz) and mean RMS are nonnegative, without
an artificial RMS upper limit. All numeric values must be finite; numeric strings,
booleans and fractional integer fields are rejected. Unknown fields are rejected.

A missing candidate value excludes it only when that field is constrained.
Constraints must never be silently relaxed. These rules define the producer's
obligations; the filtering engine is implemented in `musa.retrieval.filters`.

`filter_candidates(query, samples, catalog="proxy", descriptors=...)` requires an
explicit proxy/full catalog to avoid ambiguous role labels. It returns all evaluated
`FilterCandidate` records plus independent aggregate diagnostics; `.eligible` selects
passing records, sorted by canonical ID. No top_k truncation occurs before ranking.
Samples without the selected membership are outside the candidate universe.
Descriptor rows may cover any subset of supplied samples; unknown/duplicate IDs
and audio-hash disagreements are errors. Each candidate retains full label and
measurement provenance, plus observations for rejected constraints. No requested
constraint is short-circuited by another failure. Missing descriptor rows and field
failures are distinct recorded reasons. Observations use annotated/estimated BPM
source labels; their full provenance remains in the candidate records.
See [verification](../experiments/2026-11-05-strict-filters.md).

## Identity, provenance and responses

`Sample` uses `fsld:<sound_id>`, an explicit source ID and audited audio SHA-256.
A sound has one or two `Membership` records, each retaining canonical ID, catalog, row, legacy
ID, relative audio path, text tags, role, BPM, key and all three label provenance
records. Hash equality never merges distinct source IDs. Proxy/full differing
roles are preserved. `adapt_audited_catalogs` validates corrected exports against
traceable crosswalk and field provenance rows; it rejects mismatches. The audit's
literal JSON string `"nan"` represents a missing corrected value and maps to null
only where the corrected catalog is also null. This is an explicit compatibility
rule for audit v1, not a permissive numeric parser.

`Provenance` records source, reference, row, transformation, and separate nullable
evaluation eligibility, exclusions and policy version. Row references are zero
based file row positions, including the shared audit provenance table. They refer
to fingerprinted input files in the artifact manifest.

`Response` includes the validated query, artifact/configuration references,
`candidate_count`, `ranking_score`, results and diagnostics. Each result includes
canonical ID, path, contiguous rank starting at one, nullable dense/BM25/fused
scores, catalog-specific labels/provenance, optional descriptors and observations.
Null means unused; zero is a real score. Scores must be finite. Use the declared
ranking score descending and canonical ID ascending (lexicographic) for ties;
constraint-only responses may declare null ranking_score and sort by ID alone.
Return at most top_k; fewer or zero results are valid.

Each requested constraint has exactly one observation per result and one aggregate
diagnostic across all candidates. Observations include status, value/source,
missing/failed reason and optional BPM multiplier. Returned results must report
passed observations for every requested constraint. Aggregate passed/failed/missing
counts sum to candidate_count, and passed counts cover returned results. The
interface checks consistency; future engines must compute truthful observations
from their declared artifacts. Eligibility and filter compliance do not establish
independent musical validity or perceived relevance.

## Portable extraction artifacts

`Manifest` declares kind (`samples`, `descriptors`, `embeddings`), schema version,
output path/hash, input/catalog fingerprints, ordered successful sample IDs/audio
hashes, extraction configuration/hash, producer/code version, preprocessing,
optional model identifier, shape, dtype and failures. Configuration SHA-256 is
computed over sorted compact JSON (`configuration_hash`); nonfinite/non-JSON
configuration values are rejected. Checkpoints, embedding dimensions and
extraction parameters are declared by future producers, not frozen here.

Tables are Parquet with ordered columns `sample_id`, `audio_sha256`, `record_json`.
The final column contains a validated full Sample or Descriptors JSON record;
this envelope avoids ambiguous nested Arrow schemas and retains public JSON
round trips. Table shape is `[rows]`. Use `write_table` to produce the envelope.
Descriptor records contain estimated BPM, LFER, centroid Hz and mean RMS;
optional backward-compatible chroma has exactly 12 finite nonnegative values (or a failure); new extraction rows always include it. Each `Measurement` requires provenance and either a value or an explicit failure
reason. Partial failures remain in the table. Numerical extraction is owned by the acoustic module.

Embedding matrices use `.npy`, shape `[successful_rows, dimensions]`, declared
floating dtype and model identifier. No pickle/object arrays. Finite values only.
A separate failure list has ID, audio hash and nonblank reason. Successful IDs in
input order plus failures must account for every authoritative input sample
exactly once. Even an all-failed matrix retains a positive declared dimension.

`validate_artifact` verifies output and input file hashes using supplied roots,
table length and identity columns, nested records, declared matrix shape/dtype,
finite matrix values, unique IDs and exact ordered ID/audio-hash alignment.
Derived artifacts require authoritative `samples`; no positional repair/join or
silent reordering occurs. `verify_sample_audio` separately hashes all membership
audio copies against the sample hashes. `audit_fingerprints` records catalog,
crosswalk, provenance and audit input-manifest fingerprints for sample exports.

All file paths must be relative POSIX paths: reject absolute paths, drive prefixes,
backslashes, empty/dot/traversal components and control characters. `resolve_path`
checks containment after symlink resolution against caller-supplied roots. Artifact
output and inputs may have separate roots; audio verification has its own root.
Non-file provenance/configuration identifiers are references, not paths to resolve.

## Usage and examples

```python
from musa.retrieval.contracts import Query
q = Query.model_validate_json('{"bpm":{"target":120},"key":"Dm"}')
q.model_dump_json()
Query.model_json_schema()
```

[Fixtures](../../tests/fixtures/contracts/) contain valid/invalid JSON query,
response and manifest examples, all covered by tests. Generate schemas and a local
sample bundle with `python scripts/validate_retrieval_contracts.py`; see the
verification record for environment and actual measurements. Source catalogs and
audio are preserved. This command is an interface verification utility, not a
retrieval CLI.

## Open questions

Acoustic settings are frozen in [descriptors v1](acoustic-descriptors-v1.md); encoder checkpoint/preprocessing remains with TASK-005;
ranking and benchmark choices remain with their owning tasks in RM-001.
