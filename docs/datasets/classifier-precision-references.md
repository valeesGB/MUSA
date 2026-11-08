# Precision-focused classifier references v3

## State

Recorded reference specification; no generated audio or exclusivity labels.

## Updated

2026-11-08.

## Related records

[V3 protocol](../../benchmarks/classifier-feasibility-v3/protocol.json),
[experiment](../experiments/2026-11-08-classifier-precision-confirmation.md),
[OpenMIC source](../literature/openmic-2018.md),
[v2 specification](openmic-presence-feasibility.md),
[strings access audit](strings-reference-access.md).

## Freshness and semantics

Reuse the verified official OpenMIC v1.0.0 archive under ignored
`data/raw/openmic-2018/`. Exclude all 502 artists, track IDs and clip IDs from
both v2 splits; reject source-byte overlap with v1 or v2. The 480 new ten-second
recordings have distinct artists and byte hashes. Related releases/covers and
upstream model-training overlap have not been exhaustively identified.

The [protocol](../../benchmarks/classifier-feasibility-v3/protocol.json) owns
score-blind selection: target order piano then guitar, positive then negative,
SHA-256 ordering with a fixed seed, at most one clip per artist globally. This
meets the declared 120-positive/120-negative quota for each target without filling
shortages or changing rules after outcomes. Selection yields four disjoint primary
strata, not a natural-prevalence random sample of all music.

Reference semantics match v2: explicit relevance >=0.8 present or <=0.2 absent,
with >=3 crowd responses. Missing/ambiguous pairs remain unknown. Ten upstream
errata tracks are excluded. Preserve all original six-target annotations on every
selected clip, but primary analysis uses **only each clip's selection target**.
This retains fixed class denominators and prevents incidental co-annotations from
changing the declared reference prevalence. It does not imply that another target
is absent or exclusive. Other targets are not confirmed by this version.

## Integrity and privacy

[Provenance](../../benchmarks/classifier-feasibility-v3/reference-provenance.json)
binds archive, source CSV/checksum hashes and the frozen manifest. The archive
passes official MD5; each selected original OGG passes its source audio MD5.
Manifest SHA-256, artist and recording intersections are checked before inference
and during replay. Successful downloads do not establish annotation correctness.
Only necessary public identity/license metadata and aggregate labels are exported;
no individual annotator records, audio or weights are committed.

## Statistical population

Primary precision is conditional on the declared 50/50 reference mix. It is not
expected precision in a future generated library. Use binomial-component TPR lower
and FPR upper bounds to derive a conservative standardized precision lower bound;
see the protocol for the four-pair multiplicity adjustment and sampling assumptions.
One clip per artist avoids counting related excerpts as independent evidence.

The sample-size plan assumes TPR=0.80 and FPR=0.04 illustratively. At 120 examples
per stratum, count-gate success probability is about 0.978 under that model; this
excludes AP, development-fit availability, label error and domain shift. It is
neither measured classifier performance nor a guarantee of study power.

V2 development scores may select thresholds; v2 held-out scores may not. Both
models' v3 thresholds and the fresh manifest were committed together before any
v3 inference. Once inspected, these scores are unavailable for future confirmation.
