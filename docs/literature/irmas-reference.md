# IRMAS independent instrument references

## State

Verified source summary, 2026-11-07; bounded reference subset used for TASK-027.

## Updated

2026-11-08.

## Related records

[Literature index](index.md), [reference specification](../datasets/irmas-feasibility.md),
[experiment](../experiments/2026-11-07-classifier-feasibility.md).

## Source and provenance

The [UPF dataset description](https://www.upf.edu/web/mtg/irmas) traces IRMAS to
Bosch, Janer, Fuhrmann and Herrera, *A Comparison of Sound Segregation Techniques
for Predominant Instrument Recognition in Musical Audio Signals*, ISMIR 2012,
pp. 559–564. Citation key: `bosch2012irmas`.
The [version 1.0 archive](https://zenodo.org/records/1290750), DOI
10.5281/zenodo.1290750, supplies audio and annotations.

Training labels identify a single predominant pitched instrument in three-second
excerpts. Testing labels can identify several; UPF reports independent annotation,
cross-checking and review, and no training tracks in testing. These labels are
independent of generator prompts, but are not exhaustive absence labels or proof
of independence from every pretrained model's training collection.

## Licensing and limits

UPF states non-commercial use, no redistribution/modification, and links
CC BY-NC-SA 3.0. Keep original audio outside Git and publish only inventories,
hashes and derived diagnostic scores. Resolve these stated terms with the owner
before any redistribution. Bass/percussion and string sections are excluded from
the main pitched-instrument annotations; optional training drum flags are not a
matched held-out drum reference. No synthetic-audio validity follows.

## Reassessment — 2026-11-08

All v1 held-out scores have now been inspected. They can support exploratory
annotation-agreement/duration diagnostics only; none are untouched confirmatory
references. Non-predominant instruments remain unknown rather than absent.
The [v2 assessment](../experiments/2026-11-08-classifier-presence-feasibility.md)
uses a separate presence-annotation source and preserves v1 bytes unchanged.
