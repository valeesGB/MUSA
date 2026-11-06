# Lexical scoring and fusion v1

## State

Adopted 2026-11-05; implemented in `musa.retrieval.lexical` and `fusion`.

## Related records

[TASK-008](../tasks/TASK-008-bm25-fusion.md), [contracts](retrieval-contracts-v1.md),
[verification](../experiments/2026-11-05-bm25-fusion.md).

## Lexical representation

Index only the selected catalog membership's existing `text_tags`. Do not append
role, BPM, key, source ID or filename; proxy/full text stays separate. Tokenize by
Python Unicode casefold then maximal Unicode alphanumeric runs (`[^\W_]+`).
Punctuation, hyphens and underscores separate tokens. No stemming, stopwords,
synonyms, accent stripping or implicit musical normalization. Query tokens are
unique and sorted; repeated document tokens retain frequencies. Version is
`bm25-v1`, tokenizer `unicode-casefold-alphanumeric-v1`.

Let N include every selected membership, even empty text; avgdl includes zero
length documents. Statistics are fixed on this full catalog, never recomputed
on a query's eligible subset. For each unique query token with document count df,
score is the sum of `log(1+(N-df+0.5)/(df+0.5)) * tf*2.2 /
(tf+1.2*(0.25+0.75*dl/avgdl))`. Absent terms contribute zero; all-empty indexes
score zero without division. Python float arithmetic is used. k1=1.2 and b=0.75
use established defaults, avoiding unsupported tuning on evaluation queries.
[Lucene's primary API documentation](https://lucene.apache.org/core/9_12_1/core/org/apache/lucene/search/similarities/BM25Similarity.html)
verifies those defaults and positive IDF. This implementation records its explicit
formula and exact lengths; it does not claim bytewise Lucene parity.

## Eligibility and fusion

Run strict filters first. Score ALL eligible IDs, rank each branch by descending
score then canonical ID ascending. BM25 zero-score rows participate, including
OOV/punctuation-only text: all-zero lexical scores produce ID ranks, not an
omitted branch. This introduces a documented ID-order influence for OOV queries.
Equal-weight RRF is `1/(60+dense_rank)+1/(60+bm25_rank)`, one-based ranks;
fused ties use canonical IDs. The [original RRF paper](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf)
defines rank permutations and k=60. That precedent motivates the fixed setting;
no relevance gain on FSLD is established. No branch top_k or hidden truncation.

`rank_hybrid(query,dense_index,catalog=...,descriptors=...,query_vector=...,
use_bm25=True)` returns all rows with candidate provenance, component scores and
ranks; the engine slices final top_k. `use_bm25=False` orders by dense score and
leaves lexical/fused scores null. Constraint-only requests bypass scoring and
use canonical IDs, leaving all components null. Empty eligibility returns empty
results with filter diagnostics. Missing embeddings among eligible rows raise
an explicit coverage error; no lexical-only compensation or silent exclusions.
The engine must expose artifact failures separately from constraint diagnostics.
