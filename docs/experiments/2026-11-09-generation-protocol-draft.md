# Generated-audio protocol proposal checks

## State

Recorded planning/software observations only. TASK-028 remains in progress;
this is not generation, annotation acquisition or classifier validation.

## Updated

2026-11-09.

## Related records

[TASK-028](../tasks/TASK-028-synthetic-protocol.md),
[protocol proposal](../evaluation/generated-audio-protocol-v1.md),
[plan](../../benchmarks/generated-v1/attempt-plan.json), [experiment index](index.md).

## Question and reproducibility context

After user acceptance, PR #73 merged as `44ed3babebea396861c9f17a2c2664f7f02a172a`
on 2026-11-09; GitHub readback confirms #69 closed. Branch
`issue-58-generation-protocol` starts there. The user selected a 48-attempt proposal
and said independent annotation resources are not confirmed. No generator is selected.

The draft proposes four roles × three tempos × two timbres × two seeds, grouped
by role/tempo/timbre family. Ten seconds per attempt is a design proposal, not a
measurement. Annotation/resource and other final freeze gates remain explicit.

## Commands

From repository root, existing uv environment (Python 3.12):

```sh
uv run python scripts/validate_generated_plan.py
uv run pytest -q
git diff --check
```

Additional manual negative checks called `validate` on temporary copies with one
mutation each: duplicate attempt, missing attempt, unsupported role, boolean seed,
unapproved generator, and reversed order. All six raised ValueError; the source
plan was unchanged. No temporary files or outputs enter the collection.

## Outputs and observations

The validator reports 48 attempts, 12 for each role, 24 families and 480 requested
audio seconds. Plan byte SHA-256:
`8b7d5b27f1a8e0ba4dad8da44988da291002c31bb1302f410a8885a59dae4740`.
The complete explicit plan is committed with the draft. Full implementation suite:
189 passed, two existing warnings (Starlette/httpx and short-input librosa FFT).
Diff and local Markdown-target checks pass.

## Interpretation and limits

These checks establish proposal consistency and existing-suite compatibility.
They do not freeze unconfirmed resources or demonstrate any generation quality,
independent labels, statistical power or musical correctness. TASK-028 stays open
and in progress; its draft PR is a concrete review artifact. TASK-030 must pin a
compatible generator and resources before execution, with protocol amendment for
unsupported controls. TASK-035 prepares labeling; TASK-037 obtains actual labels.
No manuscript changes or LaTeX build are required.
