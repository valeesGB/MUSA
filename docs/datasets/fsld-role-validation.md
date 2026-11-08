# FSLD references for aggregated role-score validation

## State

Recorded reference specification for annotation-based validation; no independent
re-adjudication of musical roles or generated-domain evidence.

## Updated

2026-11-08.

## Related records

[FSLD audit](../experiments/2026-11-05-fsld-catalog-audit.md),
[role-score design](../design/classifier-role-score-sums.md),
[protocol](../../benchmarks/classifier-role-validation-v1/protocol.json),
[experiment](../experiments/2026-11-08-fsld-role-score-validation.md).

## Reference ownership and semantics

Use the existing `fsld-conservative-1` full-catalog role-eligibility table, joined
exactly by catalog/row/sample ID/source ID to the corrected catalog and identity
crosswalk. Of 9,486 full-library rows, 1,105 are role eligible: bass 77, drums 814,
keys 82, lead 132. Exclude keyword-inferred/fallback labels, conflicting/incomplete
role flags, multiple active roles and original common audit exclusions.

For every selected sound, re-read original annotation ZIP members, verify their
source SHA-256 and require all six documented instrumentation fields to be boolean
and exactly the expected role active. Preserve all source annotations, member
hashes and annotation counts. Source bass→MUSA bass, percussion→drums,
chords→keys and melody→lead. Other role flags are explicitly false, not inferred
from a missing annotation. Single-annotator records remain identified; complete
agreement does not establish independently validated acoustic correctness.

The published [FSLD source](../literature/fsld-2020.md) defines functional roles,
including guitar chords and synth bass. This is directly relevant to testing the
family-proxy mismatch. It is not a piano/guitar presence benchmark. Vocal has no
positive reference in the policy-eligible pool; fx/other outputs are unsupported.

## Split and bounded selection

Connect full-catalog clips sharing a public Freesound uploader or identical audio
bytes. This keeps uploaders, related loop variants and known duplicates together.
Use the lexicographically first uploader of each component for the predeclared
hash assignment, storing only hashed group IDs. Perceptual duplicates and related
accounts cannot be exhaustively detected; source grouping is a conservative proxy
for recording independence rather than proof of it.

Remove consistent-label byte duplicates using the lowest source ID, and exclude
conflicting-label byte groups. Split by the fixed seed/hash parity, then choose
at most three clips per uploader component per role and at most 50 per role/split
in score-blind hash order. Preserve shortages without changing seed or quotas.

| Role | Development clips / positive groups | Held-out clips / positive groups |
| --- | --- | --- |
| bass | 35 / 24 | 32 / 27 |
| drums | 50 / 41 | 50 / 44 |
| keys | 28 / 20 | 44 / 27 |
| lead | 50 / 39 | 50 / 35 |

Total 339 original WAVs: development 163 clips/99 groups, held-out 176 clips/105
groups. Group, ID and source-byte intersections are empty; proxy/full copies never
count as independent references. Prior retrieval experiments inspected this corpus,
but these classifier/role-sum outputs were not inspected before protocol freeze.

## Audio and provenance

Use complete source WAVs, verifying hashes. No clipping, resampling-policy change,
external padding, minimum-duration exclusion or repaired labels is introduced.
Observed duration ranges: development 0.484–49.089 seconds; held-out 0.857–199.939
seconds. Historical generic descriptions of all FSLD loops as 2–8 seconds do not
characterize this selected inventory. Runtime/short-clip failures remain in evidence.

[Provenance receipt](../../benchmarks/classifier-role-validation-v1/reference-provenance.json)
binds source eligibility/catalog/annotation/metadata files, mapping and adapter.
Manifests preserve original IDs, audio/annotation hashes and source flags. Source
audio/metadata remains under ignored data/; no uploader names or private participant
information are exported in manifests.

The bounded role-balanced selection differs from full-library prevalence; precision
is conditional on the selected reference mix. Group resampling accounts for repeated
clips per uploader component, with approximate rather than exact interval coverage.
Unknown model-training overlap and source-annotation error remain limits.
