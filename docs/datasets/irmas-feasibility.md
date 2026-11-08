# IRMAS classifier-feasibility reference subset

## State

Recorded specification for TASK-027 v1, not a generated benchmark or complete IRMAS evaluation.

## Updated

2026-11-07.

## Related records

[Dataset index](index.md), [source provenance and terms](../literature/irmas-reference.md),
[experiment](../experiments/2026-11-07-classifier-feasibility.md),
[frozen diagnostic protocol](../../benchmarks/classifier-feasibility-v1/protocol.json).

## Selection and identity

Development uses five excerpts per each of eleven IRMAS labels, one per recording
stem (remove final `__N.wav`), from TrainingData. Selection orders archive member
names by SHA-256 of `musa-task-027-v1` concatenated with the member name.
Held-out references use only TestingData Part1: order annotation members by the
same hash, accept an excerpt if any of its labels still needs five positives,
and retain only one excerpt per song (remove final `-N.txt`). Stop when all quotas
are met or the archive is exhausted. This is a bounded, label-stratified convenience
sample; missing quotas remain shortages. Test Part2/3 are outside this run.
No scores participate in selection. Official train/test recording separation is
source-reported; local byte-hash intersection is checked separately.

The immutable [development](../../benchmarks/classifier-feasibility-v1/development.json)
and [held-out](../../benchmarks/classifier-feasibility-v1/heldout.json) inventories
include archive/member identity, original labels, source-byte SHA-256, duration,
rate and channels. Held-out annotation members have their own byte hashes.
Development labels come from directory names. Every selected ZIP member passes CRC;
the complete Part1 archive passes its published MD5. These checks establish byte
integrity, not label correctness. Audio stays under ignored
`data/raw/classifier-feasibility/audio/`; no source audio is modified or committed.

## Meaning of metrics

Per-label thresholded scores are compared with IRMAS labels one-versus-rest.
Unlisted instruments can be present: false positives mean disagreement with
predominant-label annotations, not verified acoustic absence. Development and test
annotation density/durations differ. Report per-class support, precision, recall,
predicted fraction and inference success separately. Undefined precision is null;
failed predictions retain their reference positives and fixed denominators.

## Coverage limits

No matched main labels for bass, drums or synthesizer; cello/violin do not validate
the strings-section target. Specific guitar labels do not validate every generic
guitar subtype. This subset cannot authorize the proposed six-instrument screen.

## Reassessment — 2026-11-08

V1 held-out data is already inspected and exploratory only. Missing predominant
labels must not become acoustic-absence labels. Follow [OpenMIC v2](openmic-presence-feasibility.md)
for separate partial presence/absence references. Original v1 artifacts are unchanged.
