# Multimodal retrieval design

## State

Proposed architecture, not implemented or evaluated retrieval behavior. Ingestion
exists; feature extraction, embeddings, indexing and ranking remain to build.
[Context](../context.md) owns confirmed scope;
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md) owns execution and proposed
defaults. Saving that draft does not freeze a checkpoint or fusion configuration.

## Updated

2026-11-05; separated from the [original mixed note](../archive/2026-11-02-multimodal-retrieval.md).

## Related records

[Design index](index.md), [sources](../literature/index.md),
[FSLD specification](../datasets/fsld.md), [evaluation](../evaluation/index.md),
and [TASK-001](../tasks/TASK-001-catalog-audit.md).

## Library and retrieval flow

The proposed library preserves original audio and joins segments, descriptors,
metadata and indexes by sample ID. Identifier/provenance consistency still needs
the catalog audit: proxy and full IDs currently follow different conventions.

Offline processing would extract acoustic descriptors and shared CLAP audio/text
representations, retaining manifests and portable artifacts for extraction on the
external GPU. Additional envelope, loudness, stereo and perceptual fields in the
diagrams are candidates; the source notes do not establish that librosa extracts
all of them.

For the first deliverable, a query supplies English semantic text and explicit
musical constraints. The proposed online flow applies catalog hard filters and
acoustic thresholds, ranks eligible loops with dense and lexical retrieval, then
fuses ranks and returns traceable top-k results. RM-001 describes candidate
policies for missing values, exact key matching, tempo tolerance, deterministic
ties, full eligible-candidate ranking and RRF. These require implementation and
evaluation before they can be described as working behavior.

The broader diagram includes LLM interpretation, composition and DAW control.
Those are deferred beyond the first retrieval deliverable; reference-audio query
input is also deferred. See [alternatives](../datasets/alternatives.md) for
secondary datasets, which are not adopted for the first deliverable.

## Manuscript explanations and figures

The original design is explained in the
[retrieval chapter](../../thesis/chapters/07-multimodal-retrieval.tex).
The [library diagram](../../thesis/figures/retrieval-library.tex) and
[query diagram](../../thesis/figures/retrieval-query.tex) use short labels and
individual SVG icons. Extended field definitions are in the
[descriptor table](../../thesis/tables/retrieval-descriptors.tex).
The diagrams are assembled in the [standalone abstract source](../../thesis/chapters/00-abstract.tex),
alongside the [general pipeline](../../thesis/figures/pipeline.tex); chapter text
retains the catalog/retrieval rules. Figure presence does not demonstrate implementation.

## Open choices

- TODO: extraction methods, parameters, units, temporal summaries and uncertainty
  for each field, including applicability to loops and tonal/non-tonal one-shots.
- TODO: select and smoke-test the encoder checkpoint and preprocessing on the
  external GPU. No project checkpoint has been selected or evaluated.
- TODO: audit labels and IDs before treating metadata as ground truth; freeze
  query/result contracts and evaluation subsets through RM-001 milestone 1.
- TODO: validate lexical indexing, missing-value behavior, fusion, candidate
  counts, diversity, thresholds and weights. Proposed defaults belong to RM-001;
  measured conclusions will belong in [experiment records](../experiments/index.md).
