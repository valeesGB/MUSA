# Blinded judge pools v1

## State

Implemented for TASK-017; measured regeneration evidence is recorded separately.
This prepares judgments and does not supply relevance labels or human agreement.

## Updated

2026-11-06.

## Related records

[TASK-017](../tasks/TASK-017-judge-pools.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[protocol](../../benchmarks/judges/v1/protocol.json),
[implementation](../../src/musa/judging/pools.py),
[CLI](../../scripts/prepare_judge_pools.py).

## Inputs and invariants

The 25 original English queries and A/B/D configuration file must match the
protocol's SHA-256 fingerprints. The CLI verifies the protocol freeze receipt,
loads the existing full-library dense and acoustic manifests through their
integrity-checking loaders, and verifies the unchanged pinned CLAP encoder.
One vector per original text is reused across the systems: A performs unrestricted
dense top-five retrieval; B uses the original ID-ordered constrained baseline;
D uses the original strict hybrid retrieval. No ranker settings are tuned.

Every query/system contributes five private ranked slots, including empty and
failed retrieval slots. Canonical IDs and paths remain in `private-map.json`.
The map also preserves full retrieval outcomes, original system memberships,
within-system ranks and authoritative original audio SHA-256 values. The public
`pool.json` contains only ready query/audio units, opaque candidate IDs, split,
permitted query fields, an opaque relative audio reference and source byte hash.
Original WAV bytes are copied to opaque filenames without changing their contents.
The runner must construct its permitted judge payload rather than forwarding the
whole map or file paths to the model.

Audio is deduplicated by **query plus original audio-byte hash**, preserving all
canonical memberships, including different IDs with identical bytes. Split
ownership follows development, pilot, final in that order. A returned audio hash
belongs to its earliest split; subsequent split occurrences remain in the private
map as `withheld_split_overlap` and never enter the public pool. No substitutions
or refill retrieval are performed. Same-split reuse across different queries is
preserved because relevance is query-dependent.

Each returned source path is read as a byte snapshot, checked against its
manifest SHA-256 and decoded from that same snapshot. Empty/nonfinite/corrupt
input, missing files and inputs longer than 30 seconds are explicit exclusions;
there is no silent crop or normalization. Private audio metadata records duration,
sample rate, frame count and channel count. Later preprocessing belongs to the
judge adapter, which must implement the frozen protocol.

`manifest.json` binds protocol/freeze/prompt hashes, source query/configuration,
retrieval input manifests and encoder receipt, implementation file hashes, output
JSON hashes and every exported audio hash. Its identities are independent of the
output directory and generation timestamp. Reproduction uses a fresh empty output
directory; refusing nonempty outputs prevents mixed stale bundles.

## Query audit and human availability

All source queries must validate as English semantic queries with `top_k=5` and
form an exact, nonoverlapping protocol split partition. The source contains five
categories of five queries. Instrument descriptions and FSLD role constraints
have different granularity: for example listen-02 requests acoustic guitar while
using the broad `keys` role, and guitar/bell/kalimba requests can use `lead`.
These inherited limitations are disclosed; the original frozen requests remain
unchanged. Exact requested constraints are not independent perceptual evidence.

The old listening trial generator exports only the first hit per system, even
though source queries request five. Its 25 records contain 25 A, 23 B and 23 D
candidates. Those top-one artifacts cannot be expanded by extrapolation. This
pipeline regenerates all top-five rankings from the unchanged retrieval engine.

The user excluded the existing first-try human session. No participant records
are read, copied or committed; usable human sessions and matched query/audio/rubric
units are both zero. The interface schema records system/sample IDs and ratings,
but does not by itself prove independence, matching audio hashes or compatible
rubric anchors. Any future human collection requires its own validated protocol;
no top-five human observations follow from existing software or pool generation.

## Reproduce

Use the original pinned retrieval environment and GPU 1 when GPU 0 is reserved
for a local judge:

```sh
CUDA_VISIBLE_DEVICES=1 UV_PROJECT_ENVIRONMENT=/home/giacolees/Projects/musa/.venv \
  uv run --no-sync python scripts/prepare_judge_pools.py \
  --source-root /home/giacolees/Projects/musa \
  --protocol-dir benchmarks/judges/v1 \
  --output /home/giacolees/Projects/musa/output/judges/v1/pools --device cuda
```

Repeat with a fresh output path and compare file hashes recursively, including
opaque WAVs and private maps. Targeted checks cover deduplication, split overlap,
byte-identical reproducibility, forbidden provenance absence from public entries,
rank completion, failures, missing/corrupt/long input and query partition validity.
