# Judge protocol v1

## State

Frozen proposed evaluation contract, 2026-11-06. No inference or human agreement
measurement. Thresholds are operational diagnostic gates, not literature-backed
claims of validated musical judging. TASK-016 freezes before pilot or final runs.

## Updated

2026-11-06.

## Related records

[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[TASK-016](../tasks/TASK-016-judge-protocol.md),
[source survey](../literature/judge-hosted-models-2026-11-06.md).

## Frozen artifacts

[Protocol](../../benchmarks/judges/v1/protocol.json),
[judge prompt](../../benchmarks/judges/v1/prompt.txt),
[independent caption prompt](../../benchmarks/judges/v1/caption_prompt.txt) and
[SHA-256 manifest](../../benchmarks/judges/v1/freeze.json) are the source of truth.
`musa.judging.protocol.load_protocol` verifies their exact bytes and key invariants.
Adapters and contracts may add transport fields without changing scoring semantics;
a prompt, threshold or presentation change requires a new version and fresh pilot.

Twenty-five existing queries split into 5 development, 5 pilot and 15 final
queries, one/one/three per original category. Retain all top-5 slots for A/B/D
(maximum 75 pilot and 225 final slots). Deduplicate judging by query/audio hash,
quarantine cross-split byte identities to their earliest split, and preserve all
system/rank memberships privately. Withheld or failed slots remain in coverage
and lower-bound utility denominators; they never receive invented ratings.

The protocol specifies 10 real repeat units, 10 order pairs and exact synthetic,
identity, corruption and leakage checks, with deterministic selection keys and
metric-specific numerators/denominators. Fewer than ten eligible units or distinct
same-query pairs is insufficient no-go. Repeats use separate presentation IDs to
bypass successful-result reuse; retries retain presentation identity. Expected
corrupt-input errors are excluded from ordinary inference error rates.

Every applicable gate must pass without rounding: semantic coverage >=90%, terminal
errors <=5%, repeat differences <=1 in >=90%, order/identity/mismatch/silence
success >=90%, corrupt/leakage success 100%, and caption verbosity ties >=90%.
Nonrated controls fail unless silence explicitly permits abstention. Caption
musical fit and production usability are always unsupported/null. Exact musical
constraints remain deterministic checks. Null, tie and error never become scores;
only explicitly labeled utility lower bounds assign unobserved slots zero utility.

Decode full audio to mono 16 kHz without normalization/cropping; reject corrupt,
empty, nonfinite and >30-second inputs. Hosted execution requires verified free-only
access with disabled billing or an enforceable zero-charge quota. Keys alone do not
satisfy the gate. No inference occurred while freezing this protocol.

Deterministic final retrieval generation and hash quarantine are allowed before
a pilot go receipt. Final judge inference and output inspection require the exact
pilot-approved configuration hash. Final reliability controls use a separate fixed
seed and are reported independently; failures cannot prompt tuning on final data.

Future human agreement is explicitly unavailable. The protocol fixes matched-unit
requirements, per-rater linear weighted kappa, tie-aware Spearman, query bootstrap,
minimum overlap and undefined-statistic handling before any future collection.

## Verification

Run `uv run --no-sync pytest tests/test_judge_protocol.py -q`. Tests verify frozen
bytes, disjoint splits, denominator completeness, unsupported caption dimensions,
zero-paid-call policy and deterministic selection domain separation. The validation
helper checks configuration integrity; it does not establish model validity.
