# Strings-section reference access audit

## State

Recorded source/access observations; insufficient evidence for strings screening.

## Updated

2026-11-08.

## Related records

[Source note](../literature/medleydb-string-sections.md),
[v3 experiment](../experiments/2026-11-08-classifier-precision-confirmation.md),
[machine-readable audit](../../benchmarks/classifier-feasibility-v3/strings-reference-audit.json).

## What was obtained

Acquired the official pinned MedleyDB repository metadata, three source track lists,
and the public audio sample (415.5 MB). Data remain under ignored
`data/raw/medleydb-metadata-v3/` and `data/raw/medleydb-strings-v3/`.
The sample's published MD5 passes; its archive/member hashes are recorded.
No classifier inference, audio alteration, redistribution, owner contact or access
request was performed.

Of 330 repository metadata files, 16 identify a stem containing the exact label
`string section`: six records in v1, two in v2 and eight in the extra collection.
The official releases therefore supply **eight candidate recordings from eight
artist groups**, before activity/acoustic review. Extra records remain separately
listed; their metadata does not grant audio access/rights. These counts are
metadata observations, not validated positive-reference counts.

The public sample contains Phoenix_ScotchMorris and LizNelson_Rainfall, neither
with a string-section stem in its source metadata. It supplies zero accessible
matched positives. Missing section metadata is not used to certify absence.
Full v1/v2 audio requires owner-granted access according to the official site.
Even with access, eight distinct positive artist groups cannot supply the current
confirmation support; repeated excerpts would not create new independent groups.

## Next requirements

Obtain licensed audio with enough independent section-positive and explicit
negative recording groups; verify active sections in selected clips and review
bleed/mixed stems. Predeclare selection, splits and acceptance before inference.
Do not substitute solo violin/cello, metadata-only labels, MIDI program names or
classifier agreement for acoustic section-presence evidence. The original strings
target remains in the matrix as insufficient evidence.

## Reproduction

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/marl/medleydb.git data/raw/medleydb-metadata-v3
git -C data/raw/medleydb-metadata-v3 sparse-checkout set medleydb/data/Metadata
git -C data/raw/medleydb-metadata-v3 fetch origin 537bb7bad0601fc58e4fff8404f71658b86ef60e
git -C data/raw/medleydb-metadata-v3 checkout --detach 537bb7bad0601fc58e4fff8404f71658b86ef60e
mkdir -p data/raw/medleydb-strings-v3
curl -L --fail --retry 3 --max-time 180 -o data/raw/medleydb-strings-v3/MedleyDB_Sample.tar.gz \
  https://zenodo.org/records/1438309/files/MedleyDB_Sample.tar.gz
uv run --python .venv-screening/bin/python --no-project python scripts/audit_strings_references.py
```

The audit verifies the repository revision, downloads only the pinned track-list
resources and validates their bytes against Git. It loads YAML safely and reads
sample metadata without extracting paths or executing upstream code.
