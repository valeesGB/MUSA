# OpenMIC presence feasibility references

## State

Recorded TASK-027 v2 specification; independently annotated references, not generated audio.

## Updated

2026-11-08.

## Related records

[Source](../literature/openmic-2018.md), [v2 protocol](../../benchmarks/classifier-feasibility-v2/protocol.json),
[experiment](../experiments/2026-11-08-classifier-presence-feasibility.md),
[TASK-027](../tasks/TASK-027-classifier-feasibility.md).

## Annotation and selection contract

The official archive has partial crowd judgments of instrument presence/absence.
Use relevance >=0.8 as present, <=0.2 as absent, with >=3 responses. Other and
missing pairs remain unknown. Relevance is an aggregate confidence transformation,
not a measured event probability. No predominant-label negatives are imported from
IRMAS. Exclude all ten upstream errata track IDs before selection.

The [predeclared protocol](../../benchmarks/classifier-feasibility-v2/protocol.json)
owns exact artist hash assignment and score-blind quota selection. Select at most
one clip per artist per split; group by original track ID as well. Artist, track,
ID and source-byte intersections across splits must be empty. This is stronger
than recording separation, but does not detect covers, alternate releases or
perceptual duplicates; independence from model training is unresolved.

Freeze inventories before inference; freeze development thresholds before held-out
inference. Selection is balanced by known labels, not natural prevalence. The
[provenance receipt](../../benchmarks/classifier-feasibility-v2/reference-provenance.json)
records archive and metadata hashes and support. Verify official archive MD5 and
selected audio MD5, then retain SHA-256 for each original OGG. Audio stays ignored
under `data/raw/openmic-2018/audio/`. Preserve public source license/track fields
and aggregate annotation rows in manifests; no individual annotator data is exported.

## Coverage audit

252 development and 250 held-out clips, each 10 seconds, from 502 distinct artists.
Each covered class has at least 30 explicit positives and 30 explicit negatives
per split; most other clip/class pairs remain unknown. Metrics condition on known
pairs and report known/all coverage beside prediction coverage and failures.

| Requested target | Reference meaning | Limitation |
| --- | --- | --- |
| piano | OpenMIC piano presence/absence | Taxonomy-level label; does not establish acoustic/electric subtype validity |
| guitar | OpenMIC guitar presence/absence | Generic label, no subtype claim |
| bass | OpenMIC bass presence/absence | PANNs Bass guitar is narrower; double-bass-inclusive coverage unresolved |
| drums | OpenMIC drums presence/absence | PANNs Drum kit is narrower; no general percussion claim |
| strings | No strings-section annotation | Entire target unknown; violin/cello are not substitutes |
| synthesizer | OpenMIC synthesizer presence/absence | Does not distinguish every patch or synthesis method |

Exact single native model labels are predeclared; no score unions or maxima are
introduced after outcomes. Any qualifying result is conditional on these taxonomy
mappings and this reference population. Ten-second polyphonic music improves
annotation/duration matching over v1; it supplies neither generated-domain validity
nor exclusivity evidence. Strings-section references and independently adjudicated
generated examples remain TODO; prompts cannot supply their labels.
