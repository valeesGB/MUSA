# Default simpler MOSS benchmark v2.1

## State

Frozen operational default at the user's request. Exploratory model preference;
previous diagnostic failures remain unchanged. No validated final or human claim.

## Updated

2026-11-07.

## Related records

[TASK-025](../tasks/TASK-025-moss-default-benchmark.md),
[parent simpler task](simple-relevance-v2.md),
[frozen protocol](../../benchmarks/judges/simple-v2.1/protocol.json).

## Default and deployment

`scripts/run_judges.py` now defaults to the simpler MOSS benchmark commands.
Explicit legacy plans or `--legacy` retain complex contracts and final-go checks;
archived runtime fingerprints still require their recorded source commits.
The single-audio label/evidence contract and prompt are unchanged from v2.0.
MOSS is user-selected as the operational evaluator, not declared reliable by fiat.

Run two full replicas of the pinned MOSS model, one on each RTX A6000. The model
fits one card; replica concurrency increases throughput rather than splitting a
single generation across devices. Bind configs to device0/device1, verify all
parameters reside on the selected GPU, set the current CUDA device explicitly,
and record actual device/name/peak memory per attempt. No CPU/disk offload,
quantization, installed-package patch or network service. Workers keep models
resident for their assignments, then exit. CUDA:1 is supported explicitly rather
than relying on environment remapping.

## Benchmark scope and privacy

Use the existing frozen A/B/D top-five pools for ten development/pilot queries;
final queries remain quarantined and TASK-021 stays gated. Verify original pool,
private mapping and audio hashes. Retain all150 ranked slots:97 ready memberships,
28 input-limit,22 empty and3 overlap-withheld slots. Deduplicate to91 query/audio
units before inference; reuse one label across its ranked memberships.

System, rank, configuration identity and membership are never model inputs.
The model sees only the English description and one whole verified audio clip.
Workers receive deterministic round-robin assignments; device-specific configs
and immutable journals prevent reassignment or cache-budget resets on resume.
Add ten cross-GPU duplicate presentations, one per query, using identical query
and bytes on the opposite GPU. Require >=9/10 identical labels for an interpretable
device-stable preference. These controls test placement invariance, not semantic
accuracy. Missing/failed inference or unstable device labels withhold preference.

## Frozen preference rule

Each query/configuration retains five ranked slots. Count strong, partial,
no-match, insufficient and unassessed slots separately. Excluded/unknown slots
stay in fixed denominators; they are not mislabeled no-match. Rank configurations
by total strong-match yield, then total partial-match yield; preserve exact ties.
Also report per-query winners/ties, ready/exclusion coverage and full labels.
No old 1–5 scores, cardinal utility conversion, Recall@k or human preference claim.

Unequal input eligibility can affect strong-match yield; model preference is
conditional on the frozen usable pool. Both overall and per-query counts expose
that limitation. No observed model outcome may change this rule or prompt.

## Limits

v2.0 MOSS failed two constructed positive cases. That finding remains recorded;
selecting a default and adding hardware does not repair it. This benchmark is an
explicitly authorized exploratory comparison, not a bypass of legacy final go
receipts. No final data inference, paid calls, new humans or excluded-session access.
