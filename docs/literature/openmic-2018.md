# OpenMIC-2018 instrument presence annotations

## State

Source-verified reference candidate and recorded TASK-027 v2 use.

## Updated

2026-11-08.

## Related records

[Reference specification](../datasets/openmic-presence-feasibility.md),
[experiment](../experiments/2026-11-08-classifier-presence-feasibility.md), [index](index.md).

## Source

Humphrey, Durand and McFee, *OpenMIC-2018: An Open Dataset for Multiple Instrument
Recognition*, ISMIR 2018, pp. 438–444. Citation key `humphrey2018openmic`.
[Paper record](https://zenodo.org/records/1492445) describes 20,000 partially
annotated ten-second music excerpts, with presence and absence judgments for
20 instrument classes. These are not exhaustive labels.

[Official dataset v1.0.0](https://zenodo.org/records/1432913), DOI
10.5281/zenodo.1432913, supplies audio, aggregate and individual annotations,
metadata, checksums and sample partitions. Dataset-level terms: CC BY 4.0;
per-recording license fields are retained and must be consulted before reuse.
Official archive MD5: `e4ccf187e2bb5ab2e115416e8aafe7f4`. No audio is redistributed.

## Verified implementation details and limits

The [official repository](https://github.com/cosmir/openmic-2018), inspected at
`e0c25c616558f6acc3938a383ffcdb047e9be2af`, documents ten corrupt source-track IDs
and corrected annotations. V2 excludes all ten IDs. Its
[class map](https://github.com/cosmir/openmic-2018/blob/e0c25c616558f6acc3938a383ffcdb047e9be2af/class-map.json)
has piano, guitar, bass, drums and synthesizer, but no strings-section class.
The [aggregation parser](https://github.com/cosmir/openmic-2018/blob/e0c25c616558f6acc3938a383ffcdb047e9be2af/scripts/parse_aggregated_responses.py)
transforms signed crowd confidence into relevance. V2's confidence cutoffs are
our predeclared selection policy, not an assertion of annotation certainty.
Training overlap with Discogs/Jamendo or AudioSet has not been exhaustively audited.
No manuscript citation added in this task.
