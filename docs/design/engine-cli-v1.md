# Retrieval engine and JSON CLI v1

## State

Implemented; verification recorded in [engine/CLI experiment](../experiments/2026-11-05-engine-cli.md).

## Updated

2026-11-05.

## Related records

[TASK-009](../tasks/TASK-009-engine-cli.md), [contracts](retrieval-contracts-v1.md),
[dense bundle](dense-retrieval-v1.md), [ranking](lexical-fusion-v1.md).

`from musa.retrieval import RetrievalEngine, Query, Response` is the public API.
`RetrievalEngine(bundle, audio_root, catalog='proxy', encoder=None,
descriptor_manifest=None, descriptor_root=None, descriptor_input_root=None)`
validates portable manifests, fingerprints and identity before retrieval. Paths
are pathlib Paths. Descriptor output/input roots default to its manifest directory;
pass the original samples artifact directory as descriptor_input_root when separate.
A selected catalog membership is required for a candidate. No data is written.

`encode_query(Query)` returns the unit text vector (None for constraint-only).
`verify_encoder()` permits compatibility verification during separately timed
initialization. The encoder must implement the adopted ClapEncoder API; compatibility prompts
and tokenizer fingerprint are checked once per engine. Reuse one engine/encoder
for repeated queries. `retrieve(Query, query_vector=None, use_bm25=True)` returns
Response; precomputed vectors permit separate encoding/ranking measurements and
must come from a compatible encoder. Vector compatibility is caller-owned when
bypassing encode_query. Shape, finiteness and normalization are still checked.

Strict filters evaluate the complete candidate universe. Ranking uses all eligible
rows; final top_k is applied once. `use_bm25=False` selects dense ranking while
preserving every hard constraint. Constraint-only requests use ID order with null
scores. Missing descriptors exclude candidates for requested fields with missing
diagnostics; no threshold is inferred or relaxed. Missing eligible embeddings are
errors. `dense_index`, `descriptors`, and `artifact_failures` expose validated inputs
and extraction failures for evaluation; failures are also retained in the referenced
embedding manifest. Every returned audio path must exist within audio_root.
Audio existence is checked; per-query full audio hashing is not performed.

`musa-retrieve` (installed console entry), `python -m musa.retrieval.cli`, or
`python scripts/retrieve.py` accepts `--query PATH` or stdin via `--query -`.
See root README for complete commands. Successful stdout contains only a contract
Response JSON; third-party model chatter goes to stderr. Errors produce an error
object on stderr and exit 2, without a partial Response. Parser usage errors also
exit 2. Text queries require `--checkpoint`; constraint-only queries do not load
CLAP. Missing files, corrupt/incompatible artifacts, invalid queries and failed
encoder compatibility never silently fall back to a weaker retrieval mode.
