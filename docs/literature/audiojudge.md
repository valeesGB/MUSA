# AudioJudge

## State

Verified source summary, 2026-11-06: publisher metadata and abstract checked.
Speech evaluation evidence; transfer to music retrieval remains unvalidated.

## Updated

2026-11-06.

## Reference

- Title: *AudioJudge: Understanding What Works in Large Audio Model Based Speech Evaluation*.
- Authors: Potsawee Manakul, Woody Haosheng Gan, Michael J Ryan, Ali Sartaz Khan,
  Warit Sirichotedumrong, Kunat Pipatanakul, William Barr Held, Diyi Yang.
- EACL 2026, Volume 1: Long Papers, pp. 3644–3663.
- [Publisher record and paper](https://aclanthology.org/2026.eacl-long.168/).
  DOI: [10.18653/v1/2026.eacl-long.168](https://doi.org/10.18653/v1/2026.eacl-long.168).
- Citation key: `manakul-etal-2026-audiojudge` (source key; not added to manuscript bibliography).

## Relevant findings and limits

The authors study audio models judging speech characteristics and system-level
human preferences. They examine audio concatenation, in-context examples and
multi-aspect judging, and identify positional and verbosity biases.

For MUSA, these findings motivate repeat/order controls and separate scoring
dimensions. This is a proposed methodological transfer: speech-system preference
results do not validate music-loop relevance, exact tempo/key judgments or
production usability. No published correlation is a MUSA measurement.

## Open questions

- [TASK-015](../tasks/TASK-015-judge-survey.md): inspect full methods, code and
  candidate applicability before proposing the music protocol.

## Related records

[Literature index](index.md), [RM-002](../roadmaps/RM-002-audio-language-judges.md),
[evaluation index](../evaluation/index.md). Manuscript integration: TODO after study evidence.
