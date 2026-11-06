# Judge protocol v1.5: constrained native MOSS output

## State

Frozen remediation at the user's request. Native development passes and the full
pilot completes with 102/102 valid outputs, but reliability is no-go. Prior v1.4
failures remain unchanged. [Evidence](../experiments/2026-11-06-moss-structured-judge.md).

## Updated

2026-11-06.

## Related records

[TASK-023](../tasks/TASK-023-open-audio-judges.md),
[parent v1.4](judge-protocol-v1.4.md),
[bundle](../../benchmarks/judges/v1.5/protocol.json).

## Change and rationale

MOSS previously generated incorrect status names and incomplete JSON. Use the
existing `lm-format-enforcer-regex-v1` grammar during greedy generation, rather
than coercing finished output. The grammar binds schema/request/candidate identity
and permitted statuses while retaining model choices for ratings, brief evidence,
overall abstention and semantic preference. Strict response validation still runs.
A valid schema does not establish musical reliability or independence.

Pinned model, four upstream native source hashes, audio preprocessing and separate
candidate spans remain unchanged. Keep BF16/SDPA, GPU 0, disabled thinking,
768 new tokens, seed 20261106 and the 120-second cooperative generation deadline.
`requirements/moss-structured.lock` adds LMFE 0.11.3 and interegular 0.3.3 while
constraining every existing package to the prior MOSS lock. Model loading and
format setup are separate from generation telemetry. Completed and failed
presentations remain immutable on resume.

Prompt/rubric bytes, retrieval, pool, splits, all control counts and thresholds
are unchanged. No score tuning, output repair, hosted requests, human collection
or TASK-021. Local resource unavailability is explicitly pending in analysis,
consistent with hosted resource failures; it is not a measured reliability no-go.
