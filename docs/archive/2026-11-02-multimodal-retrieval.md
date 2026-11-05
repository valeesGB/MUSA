# Multimodal retrieval: sources and proposed design

## State

Archived mixed source/design/export note. Preserved original body; current guidance
is split into [source notes](../literature/index.md), [proposed design](../design/multimodal-retrieval.md),
[dataset specification](../datasets/fsld.md), [evaluation proposals](../evaluation/index.md),
and [export instructions](../manuscript/exports.md).
The 9,455 count, secondary dataset selection, unresolved query-language wording,
and page indices below are historical; see [TASK-001](../tasks/TASK-001-catalog-audit.md)
and [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) before reuse.

## Updated

2026-11-05 (archived).

## Related records

[Archive index](index.md) and [migration record](../experiments/2026-11-05-docs-reorganization.md).

## Original note

Verified on 2026-11-02. This is a design proposal, not an implemented system.

## Primary sources

- [librosa 0.11.0 feature extraction](https://librosa.org/doc/0.11.0/feature.html):
  documents MFCC, chroma, RMS, spectral statistics, zero-crossing rate and tempo.
- [librosa 0.11.0 beat and tempo](https://librosa.org/doc/0.11.0/beat.html):
  documents beat tracking and predominant local pulse estimation.
- [LAION-AI CLAP](https://github.com/LAION-AI/CLAP): official implementation
  exposes audio and text embeddings; candidate for a shared retrieval space.
  No checkpoint has been selected or evaluated for this project.

## Project proposal

See `thesis/chapters/07-multimodal-retrieval.tex` and the two diagrams in
`thesis/figures/retrieval-{library,query}.tex`. The library preserves originals
and joins segments, descriptors, metadata and indices by sample ID. Retrieval
combines hard filters, shared audio/text embeddings, lexical candidates and
reranking. Additional descriptors (envelope, loudness, stereo and perceptual
annotations) are candidate fields, not claims that librosa extracts them all.

The diagrams use short labels and individual SVG icons. Extended descriptor
definitions are in `thesis/tables/retrieval-descriptors.tex`; catalog and
retrieval rules remain in the chapter text after the diagrams.
The two diagrams are assembled in `thesis/chapters/00-abstract.tex`, alongside
the general pipeline; the retrieval chapter refers back to these figures.

## Open decisions

- Datasets selected: FSLD (Freesound Loop Dataset, 9,455 loops under CC) as the primary production library, MedleyDB for multitrack stem validation, and MusicCaps/SDD for cross-modal baseline retrieval. See `docs/experiments/datasets.md`.
- TODO: extraction methods/parameters, units, temporal summaries and uncertainty
  for each field; applicability to loops, tonal and non-tonal one-shots.
- TODO: encoder/checkpoint, query language handling, vector index and filtering.
- TODO: missing-value policy, lexical index, fusion method, candidate count,
  top-k, diversity, weights and thresholds.
- Evaluation metrics and ablation protocol defined: see `docs/experiments/retrieval-metrics.md` and `docs/experiments/ablation-study.md`.

## Reproduction

Run `make thesis` from the repository root. The diagrams reuse the individual
SVG icons, converted by `make figures`; layout and text remain native TikZ.
`output/pdf/multimodal-retrieval.pdf` is an export of thesis PDF pages 5–6
using `pypdf.PdfWriter.add_page` for zero-based indices 4 and 5, excluding
`/Annots` so exported pages do not carry document-level links. The full abstract
export uses indices 1 through 5 (five pages). This preserves the source content
streams and extractable text.

Locate pages again if manuscript assembly changes. Annotations and links are omitted in the standalone exports.
