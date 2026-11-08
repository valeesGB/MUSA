# MedleyDB string-section reference access

## State

Verified source and metadata audit; no string-class classifier validation.

## Updated

2026-11-08.

## Related records

[Dataset/access audit](../datasets/strings-reference-access.md),
[TASK-027](../tasks/TASK-027-classifier-feasibility.md), [literature index](index.md).

## Sources and interpretation

Bittner, Salamon, Tierney, Mauch, Cannam and Bello, *MedleyDB: A Multitrack Dataset
for Annotation-Intensive MIR Research*, ISMIR 2014. Citation key
`bittner2014medleydb`. [Official description](https://medleydb.weebly.com/description.html)
defines string section as multiple string instruments. It distinguishes metadata
instrument identities from automated stem-activity annotations; activity labels
were not manually corrected. Bleed and mixed stems require further review before
assigning exhaustive clip presence/absence labels.

The [official download page](https://medleydb.weebly.com/downloads.html) specifies
CC BY-NC-SA 4.0, requests consent before republishing audio, and requires access
requests for full v1/v2 audio. No owner was contacted or access request sent.

[Official Python/annotation repository](https://github.com/marl/medleydb), pinned
at `537bb7bad0601fc58e4fff8404f71658b86ef60e`, includes separate v1, v2 and extra
track lists. Metadata in the extra collection does not establish the official
releases' audio availability or licensing. Its source code MIT license must not
be confused with audio rights.

[Public sample](https://zenodo.org/records/1438309), DOI 10.5281/zenodo.1438309,
version 1.0, official MD5 `dbb5b4ff5122233915d04cab4486ead1`, was acquired unchanged
under ignored `data/` and audited. Measured coverage and reproducible commands live
in the dataset note. No manuscript citation or classifier inference was added.
