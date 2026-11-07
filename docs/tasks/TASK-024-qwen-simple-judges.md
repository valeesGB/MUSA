# TASK-024: Test Qwen3-Omni Instruct, then simplify relevance judging

| Field | Value |
| --- | --- |
| ID | TASK-024 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | in_progress |
| Created | 2026-11-06 |
| Updated | 2026-11-07 |
| Dependencies | TASK-020, TASK-023 |
| GitHub issue | [#50](https://github.com/valeesGB/MUSA/issues/50) |

## Objective

The user requests sequential work: test Qwen3-Omni Instruct first against the
existing task, then implement and test a simpler semantic-relevance task. Preserve
previous outcomes and stop before TASK-021/final inference.

## Prerequisites and constraints

Based on unmerged PR #49 (`95fba08`), retaining #47/#42–#46 prerequisites. No paid
calls, new human collection, excluded-session access, retrieval changes or merge.
Work one issue/one agent at a time. Pin model/source/locks and retain failures.
Simplification is a new target, never a retroactive threshold relaxation. Keep
final-split data quarantined; development diagnostics cannot establish semantic
validity or replace independent held-out evaluation.

## Implementation steps

1. Pin/download/hash-check Qwen3-Omni Instruct, native text-only non-thinking
   adapter and v1.6 existing-task profile. Verify development acceptance/resume;
   run unchanged full reliability controls if accepted.
2. Record Qwen's existing-task outcome before implementing the simpler task.
3. Version a separate single-query/single-audio, semantic-only contract with
   no/partial/strong match and explicit insufficient-evidence output; use an
   audio-only prompt and brief audible explanation, not numeric production scores.
4. Freeze/test deterministic development diagnostics, strict binding, invalid
   inputs, repeats, byte identity, silence, leakage, raw output, usage and resume.
   Keep unverified semantic validity explicit; no final-inference go implied.
5. Independently recompute evidence; update memory and open an unmerged PR.

## Acceptance criteria

- [x] Qwen exact model identity/access/license/resource and isolated runtime recorded.
- [x] Qwen existing-task development and eligible reliability outcome recorded first.
- [x] Separate simpler task implemented without old score/threshold reinterpretation.
- [ ] Deterministic diagnostics and independent evidence/resume verification complete.
- [ ] Task, registries, experiment/decision/status and PR delivery updated.

## Evidence and next action

Qwen3-Omni Instruct revision `26291f793822fb6be9555850f06dfe95f2d7e695`,
70,523,299,202 weight bytes, ungated. Metadata declares `license: other` and
`license_name: apache-2.0`. Use the existing isolated Omni lock, two explicit
A6000 GPUs, BF16/SDPA and no offload. Native talker is disabled for text-only
output. Downloads and adapter development are active; no new acceptance claim.

## Related records

[Prior task](TASK-023-open-audio-judges.md), [task registry](index.md),
[MOSS evidence](../experiments/2026-11-06-moss-structured-judge.md).

[Qwen native development](../experiments/2026-11-06-qwen-instruct-existing-task.md) passes both modes; 125 judging tests pass. All weight hashes verified. Full unchanged-task pilot running before simplification.

Delivery in progress: [draft PR #51](https://github.com/valeesGB/MUSA/pull/51), open/unmerged against main, closes #50, based on unmerged #49/#47/#42–#46. Not ready until Qwen and subsequent simpler-task work complete.

Qwen existing-task pilot completed before simpler implementation: 102/102 valid, no errors/missing work, no-go (coverage37/42, repeats8/10, order3/10, real-over-silence8/10). Identity/silence10/10 pass. All nine gates independently recounted; terminal resume and failed receipt verified. Next: separate simpler development diagnostic.

## Simpler-task implementation — 2026-11-07

[Separate v2.0 contract](../evaluation/simple-relevance-v2.md) is implemented after
Qwen's complete v1.6 outcome was saved and independently recounted. It selects
12 development units and 50 single-input control presentations per model, plus
22 pre-provider checks. Constructed crossed tone/pulse controls prevent constant
or query-only success. 138 judging tests pass in Omni; 33 focused tests pass in
MOSS. Native runs follow implementation/configuration freeze. No semantic/final go.
