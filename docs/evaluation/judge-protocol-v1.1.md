# Judge protocol v1.1: constrained generation amendment

## State

Frozen development amendment, 2026-11-06, for TASK-019 format remediation.
The original v1 bundle and its failed smoke evidence are preserved unchanged.
A fresh pilot is required; this amendment does not authorize final execution.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md),
[v1 protocol](judge-protocol-v1.md),
[amended bundle](../../benchmarks/judges/v1.1/protocol.json),
[freeze](../../benchmarks/judges/v1.1/freeze.json),
[format implementation](../../src/musa/judging/structured.py), [evaluation index](index.md).

## Change and rationale

The v1 development audio model produced pseudo-JSON/captions, while the text
judge produced invalid abstention fields. V1.1 adds generation-time token filtering
with `lm-format-enforcer==0.11.3` for local audio and caption text judgments.
No completed response is repaired, clamped, interpreted as a score or replaced.

A request-specific grammar fixes only schema syntax, metadata, candidate IDs/order,
supported dimensions and valid combinations of status/score/preference. The model
chooses scores, evidence, ties, preferences and abstentions. Evidence is English
ASCII, 1–20 words. Model/runtime errors remain explicit adapter failures; lack
of evidence can always produce a complete abstention with no scores. Original
strict validation still runs on raw generated text, including truncated output.

The implementation uses the upstream [token-filter integration](https://github.com/noamgat/lm-format-enforcer/blob/v0.11.3/lmformatenforcer/integrations/transformers.py)
and [regular-expression support](https://github.com/noamgat/lm-format-enforcer/blob/v0.11.3/README.md).
Tokenizer special IDs are cached once during vocabulary traversal; this preserves
the token set while avoiding repeated conversion of Qwen2-Audio's many special
tokens. The model output-vocabulary size bounds the tokenizer data.

The natural-language prompts, anchored rubrics, source queries/configuration,
splits, controls, thresholds, failure denominators and analysis remain byte- or
content-identical to v1. New protocol/package/source hashes distinguish caches.
Independent caption generation stays unconstrained; hosted decoding stays unchanged.
The separate captioner provenance is retained when replaying saved development
captions; its earlier generation identity is not relabeled as v1.1.

## Limits and next gate

Constrained syntax does not establish music understanding, trustworthy evidence,
control sensitivity or human agreement. V1's hallucinated silence caption remains
an unresolved measured limitation. Use only development observations for remediation;
TASK-020 must run a fresh pilot for the amended configurations. No pilot/final
outcomes were consulted. The v1 pool may supply unchanged retrieval/audio inputs,
but any new study plan must bind the v1.1 protocol hash explicitly.
