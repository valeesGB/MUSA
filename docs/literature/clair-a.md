# CLAIR-A

## State

Verified source summary, 2026-11-06: arXiv metadata/abstract and official repository
checked. Caption-evaluation method; MUSA caption-based judging is a proposed adaptation.

## Updated

2026-11-06.

## Reference

- Title: *CLAIR-A: Leveraging Large Language Models to Judge Audio Captions*.
- Authors: Tsung-Han Wu, Joseph E. Gonzalez, Trevor Darrell, David M. Chan.
- arXiv:2409.12962, first submitted 2024-09-19, v2 dated 2025-08-11;
  arXiv records acceptance to ASRU 2025.
- [Report](https://arxiv.org/abs/2409.12962),
  [DOI](https://doi.org/10.48550/arXiv.2409.12962),
  [official implementation](https://github.com/DavidMChan/clair-a).
- Citation key: `wu2024claira` (proposed; not in manuscript bibliography).

## Relevant findings and limits

CLAIR-A uses language models to assess audio-caption semantic similarity. The
implementation takes candidate and reference caption strings; the paper reports
comparisons with human caption judgments.

A MUSA audio-to-caption-to-query-fit pipeline would be an adaptation, not direct
replication of reference-caption scoring. Its text judge cannot recover audio
details lost or hallucinated by the captioner. Captioner and judge need separate
versions/prompts/provenance; captions must not copy the retrieval query or catalog
tags as evidence. Published caption findings do not validate music-loop relevance
or exact musical constraints. No MUSA result is established.

## Open questions

- [TASK-015](../tasks/TASK-015-judge-survey.md): choose candidate captioners and
  evaluate the information-loss and circularity risks before pilot shortlisting.

## Related records

[Literature index](index.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md).
Manuscript integration: TODO after study evidence.
