# Standalone FIGMA comparison v1

## State

Frozen before retrieval outcomes and MOSS inference; exploratory comparison.

## Updated

2026-11-07.

## Related records

[TASK-026](../tasks/TASK-026-figma-retrieval.md),
[original benchmark](default-moss-benchmark-v2.1.md).

## Retrieval

Use official FIGMA source revision 0180a03f72fa78ff821e41af6ba045be6b9b91d2,
FIGMA checkpoint ed03b15ada20dc77f7b75d338176bec8b0f42b0a,
MuQ 0562a57814f6f8bbd9fdea0a25921a2fce1a841a, and
E5 274baa43b0e13e37fafa6428dbc7938e62e5c439. Pin local artifacts and
verify checkpoint keys before inference. Use float32 evaluation, mono 24 kHz,
first ten seconds and zero padding, raw descriptions, 128-token max-length
padding/truncation, normalized 512-dimensional global embeddings. Any necessary
native compatibility fix must be documented before full extraction.

Inventory is exactly the authoritative full membership in
`data/processed/full_library_run/imported/dense/`, with all IDs and byte hashes.
No MOSS filtering before exact cosine ranking; float64 dot products with canonical
ID ascending for ties. Retrieve five for listen-01/02/06/07/11/12/16/17/21/22 only.
Failures remain explicit; incomplete extraction prevents a full-library claim.
Separate model loading, extraction, text encoding, ranking and judging timings.

## Split ownership and judgments

Create a new comparison artifact; preserve old plans, ranked outputs and labels.
Recompute earliest development-before-pilot ownership over the UNION of old
A/B/D non-final slots and the new FIGMA slots, including over-limit results.
All systems use that same union ownership in this comparison. Later pilot audio
is withheld even if previously judged; do not reuse its old label in the new
comparison. Original results remain historical and may differ in coverage.
Final query content and labels are neither read nor inferred. For future final
work, new non-final ownership must join the quarantine ledger before admission.

Use unchanged simpler single-audio MOSS prompt and native preprocessing. Blind
system, rank, scores and catalog metadata. Prefer fresh inference for all eligible
FIGMA units; reuse old A/B/D labels only after exact request/audio/runtime identity
validation. Record reuse separately. Deduplicate identical query/audio units;
retain all 200 slots. Ten cross-device controls require >=9/10 identical labels;
otherwise withhold an overall preference. Missing/failed work also withholds it.

## Frozen summaries

Compare total strong matches over 50 fixed slots per system, then partial matches;
preserve exact ties. Report per-query counts/winners, exclusions by reason,
insufficient evidence, assessed counts and strong/assessed conditional rates.
No additional rank-aware metric, cardinal utility, recall or significance claim.
Independent recount must reproduce all counts and preference from sealed raw labels.
Unequal eligible coverage affects yield. These are exploratory model-derived
semantic labels, not human accuracy, exact musical-constraint correctness or a
validated judge go. Retrieval defaults, earlier failures and TASK-021 gates remain.

## Native compatibility clarification before retrieval — 2026-11-07

The full inventory includes one zero-frame WAV. Official `load_audio_batch`
zero-pads it to ten seconds; do the same rather than introducing an empty-audio
retrieval exclusion. Retain the first wrapper-rejection receipt and retry only
that uncached row. All previously cached finite nonempty rows have identical
preprocessing. This correction is based on source behavior before any FIGMA
ranking or MOSS labels, not outcome tuning. The original file and hash remain;
MOSS separately rejects empty inputs if retrieved.
