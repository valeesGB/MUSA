# LAION-AI CLAP

## State

Official source rechecked 2026-11-05. A pinned music checkpoint is implemented
and adopted after [GPU/CPU acceptance](../experiments/2026-11-05-clap-gpu-validation.md). See the
[candidate protocol](../design/clap-candidate-v1.md) and
[measured experiment](../experiments/2026-11-05-clap-validation.md).

## Updated

2026-11-05.

## Reference

- Title: *CLAP: Contrastive Language-Audio Pretraining* (official repository).
- Author/organization: LAION-AI.
- Source: [official implementation](https://github.com/LAION-AI/CLAP).
- Citation key: `laionClap` in [bibliography](../../thesis/bibliography.bib).
- Source revision: `1fd4c37df5ffbfcfbad5415c170bc66cf94c9994`; accessed 2026-11-05.

## Relevant findings and limits

The retained summary says the implementation exposes audio and text embeddings,
making it a candidate for a shared retrieval space. It establishes no project
checkpoint, dimensionality, preprocessing, retrieval quality or extraction cost.
Those choices require a documented smoke test and manifest before indexing.
The current input scope is English text plus explicit constraints; perceived
stylistic relevance remains unvalidated without independent judgments.

## Related records

[Literature index](index.md), [design](../design/multimodal-retrieval.md),
[retrieval chapter](../../thesis/chapters/07-multimodal-retrieval.tex),
[RM-001](../roadmaps/RM-001-multimodal-retrieval.md), and
[original source note](../archive/2026-11-02-multimodal-retrieval.md).

## Candidate-source verification — 2026-11-05

Rechecked the [official pretrained-model guidance](https://github.com/LAION-AI/CLAP#pretrained-models)
and [pinned source](https://github.com/LAION-AI/CLAP/tree/1fd4c37df5ffbfcfbad5415c170bc66cf94c9994).
It recommends `music_audioset_epoch_15_esc_90.14.pt` for music and specifies
`HTSAT-base` with fusion disabled. The [checkpoint file](https://huggingface.co/lukewys/laion_clap/blob/b3708341862f581175dba5c356a4ebf74a9b6651/music_audioset_epoch_15_esc_90.14.pt)
publishes its SHA-256; the pinned [RoBERTa repository](https://huggingface.co/FacebookAI/roberta-base/tree/e2da8e2f811d1448a5b465c236feacd80ffbac7b)
provides tokenizer/configuration inputs. Upstream hook code specifies 48 kHz,
int16 round-trip quantization, 77-token padding/truncation and repeat-pad filling;
long non-fusion inputs normally use random cropping. MUSA's deterministic crop
and candidate implementation are documented in [candidate v1](../design/clap-candidate-v1.md).
These sources justify a candidate, not project adoption or measured retrieval quality.
