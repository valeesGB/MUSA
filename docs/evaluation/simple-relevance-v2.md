# Simpler semantic relevance task v2.0

## State

Frozen development diagnostic, completed for Qwen and MOSS with one failed gate
each; [observations](../experiments/2026-11-07-simple-relevance.md). This
is a new target, not a relaxation or reinterpretation of previous no-go results.
No final-inference authorization or human semantic ground truth.

## Updated

2026-11-07.

## Related records

[TASK-024](../tasks/TASK-024-qwen-simple-judges.md),
[Qwen existing-task result](../experiments/2026-11-06-qwen-instruct-existing-task.md),
[frozen bundle](../../benchmarks/judges/simple-v2.0/protocol.json).

## Contract and scope

One English description and one whole verified audio clip. The model returns
only `label` and 1–20 words of audible `evidence`. Labels are `no_match`,
`partial_match`, `strong_match`, or `insufficient_evidence`. There is no conversion
to previous 1–5 scores, pairwise preference, production usability or musical-fit
rating. Numeric BPM/key compliance stays with the existing deterministic engine.
The direct-audio prompt contains no caption instructions. IDs, paths, membership,
rank and expected labels remain outside model input; journals bind the exact
request/configuration and original/processed audio hashes.

Reuse pinned Qwen Instruct and MOSS native runtimes and their isolated locks;
unchanged BF16/SDPA, seed, 768-token generation budgets, timeouts and whole mono
16 kHz <=30-second audio. A short generation-time regex enforces only the new
response schema. Strict duplicate-key/schema checking still rejects malformed
responses without repair. This contract has a separate protocol/configuration
fingerprint and cannot inherit an old reliability go.

## Frozen development selection and controls

Use only the original development inventory, preserving pool/split ownership.
Select 12 unique query/audio units deterministically: one hash-ranked unit per
original development query, then hash-ranked remaining units. Report excluded
blank/non-English descriptions and available inventory; never use final queries.
These real-loop units have no independent human relevance labels.

Per model: 12 ordinary single-clip judgments, ten independent repeats, ten
byte-identical ID aliases, ten silence trials, ten constructed positives and ten
constructed negatives: 62 generations. Add two corrupt-input fixtures and twenty
metadata allowlist/invariance checks before provider invocation. All scheduled
work and failures remain in denominators; completed/failed presentations are
immutable on resume, with bounded interrupted/timeout attempts retained.

Construct ten four-second signals: five steady pure tones (110,165,220,330,440 Hz)
and five brief regular pulse trains (.25,.35,.45,.55,.65-second intervals). Each
signal is presented with BOTH descriptions: continuous steady tone without gaps,
and brief pulses separated by silence. Matched descriptions expect `strong_match`,
crossed descriptions expect `no_match`. Query frequencies are balanced across
positive/negative cases, preventing a constant or query-only predictor passing.
The constructor supplies mechanical labels, not natural musical ground truth.
Write minimal timestamp-free float WAVs, canonicalizing signed zero to match the
existing arithmetic-mean preprocessing. Shared frozen fixtures are verified and
reused across runtime environments; no normalization or amplitude tuning.

## Diagnostic checks and limits

Use exact fractions: real-label coverage >=0.9, ordinary terminal errors <=0.05,
exact rated-label repeat/ID invariance >=0.9, silence low/insufficient outcome
>=0.9, constructed positive/negative correctness >=0.9, corruption2/2 and
leakage20/20. Insufficient real labels reduce coverage; insufficient repeats do
not count as stable rated judgments. Silence permits no-match or insufficient.
Joint-input order/identity-preference and unmatched-real-versus-silence gates are
inapplicable to this single-clip target. Earlier thresholds/results remain intact.

Summaries return `diagnostic-pass`, `diagnostic-fail`, or resource/missing-work
`pending`; always `final_authorized:false` and `semantic_validity:unvalidated`.
Even perfect constructed controls cannot validate style adjectives or ranking
quality on real music. Independent matched natural-loop labels and held-out
validation remain TODO, requiring separately authorized data. No human collection,
excluded-session access, paid calls, TASK-021 or final inference.
