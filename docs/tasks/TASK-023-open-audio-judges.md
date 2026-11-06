# TASK-023: Evaluate newer open-weight audio judges

| Field | Value |
| --- | --- |
| ID | TASK-023 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | TASK-019, TASK-020 |
| GitHub issue | [#48](https://github.com/valeesGB/MUSA/issues/48) |

Latest result: MOSS v1.5 now generates valid judgments, but the complete pilot is
reliability no-go. See the remediation completion record below. Earlier
v1.3/v1.4 failures remain historical evidence.

## Objective

Find whether newer open-weight candidates can provide a reliable local judge after
TASK-020's empty shortlist. The user authorized execution, starting with Qwen3-Omni
Thinking, and requested assessment of MOSS-Music, FIGMA and NVIDIA Audio Flamingo.
Step-Audio-R1 is another surveyed candidate. Stop before TASK-021.

## Prerequisites and constraints

Preserve all previous protocols, manifests and failed/pending outcomes. No paid
calls, human collection, excluded first-try access, retrieval changes or final
inference. Work one agent/one issue at a time. Candidate changes are separately
versioned; develop only on development queries. Keep all reliability thresholds,
selection, corpus/splits and controls unchanged for a fresh eligible-candidate pilot.

## Implementation steps

1. Pin candidate sources/weights; audit licenses, native input/output and resources.
2. Lock an isolated uv environment and implement explicit candidate-bound adapters.
3. Verify whole-audio pointwise/pairwise generation, strict final output, input/error
   handling, cache/resume and actual resource telemetry on development only.
4. Freeze implementation/configuration and run the full pilot only for candidates
   passing development acceptance. Record exact go/no-go or resource-aware pending.
5. Register evidence and deliver the scoped issue through a PR without merging.

## Deliverables

- Verified candidate assessment and reproducible bounded development evidence.
- Versioned adapter/configuration plus pilot evidence for eligible candidates, or
  explicit evidence-backed blockers. No model is presumed reliable.

## Acceptance criteria

- [x] Exact identities, access/license/resource audit and runtime lock recorded.
- [x] Native pointwise/pairwise acceptance or explicit input/resource blockers recorded.
- [x] Strict output/channel binding, malformed/missing input, timeout and cache/resume verified.
- [x] Eligible candidates receive fresh frozen controls and exact gate evidence; unavailable candidates stay pending.
- [x] Experiment, task/registry, roadmap/status and PR delivery record outcomes and limitations.

## Verification evidence

[Dated experiment and sanitized raw evidence](../experiments/2026-11-06-open-audio-judges.md)
record exact source/weight/lock identities, real native generations, all failures
and terminal resume. Qwen pointwise passes, but all three pairwise attempts exceed
180 seconds. MOSS accepts separate audio arrays and runs on one GPU, but both
responses fail strict schema validation. Neither profile is admitted to a pilot;
these development blockers do not establish musical unreliability.

117 focused judging tests pass; 29 also pass in the isolated MOSS environment.
Independent raw parsing and manifest/receipt/config seals verify the published
artifacts. FIGMA is a retrieval comparator, NVIDIA joint input remains unverified,
and Step access remains pending. Earlier pilot evidence remains unchanged.

## Original blockers and next action (before remediation)

This scoped development/source-assessment deliverable is complete with explicit
blockers, not a reliable judge selection. Proposed follow-up: separately version
MOSS constrained output or Qwen runtime/deadline remediation; verify development
again before a fresh full pilot. Step needs access; NVIDIA needs verified native
joint input. No final inference or TASK-021 execution is authorized by this result.
PR delivery is recorded below; issue #48 remains open until merge.

## Related files and memory

[Prior pilot](TASK-020-judge-pilot.md), [matrix](../evaluation/judge-survey-v1.md),
[task registry](index.md), [candidate audit](../evaluation/judge-open-candidates-v2.md), [decisions](../decisions.md).

## Change history

- 2026-11-06: User authorized newer open-model execution and added three repositories for assessment.

## Delivery

[PR #49](https://github.com/valeesGB/MUSA/pull/49) is ready for review, open and
unmerged against main, with `Closes #48`. Commits `8d78366` and `e8ea297` contain
the new candidate work; unmerged PR #47 and #42–#46 remain disclosed prerequisites.
Issue #48 stays open until merge. No new reliable configuration was selected.

## MOSS remediation authorized — 2026-11-06

The user requested making MOSS work. V1.5 adds generation-time schema constraints
under a separate lock, preserving v1.4 failures and all pilot thresholds. Native
pointwise/pairwise development checks precede the fresh pilot. No TASK-021.

[Remediation experiment](../experiments/2026-11-06-moss-structured-judge.md): native
pointwise/pairwise now pass with generation-time constraints. 121 judging tests
pass. Implementation/configuration frozen at `bc57bbf`; fresh full pilot running.
Earlier development conclusions above remain historical and are not erased.

## MOSS remediation completed — 2026-11-06

V1.5 fixes native output compliance: 102/102 pilot generations are valid, with no
errors or missing work. The full pilot is reliability no-go: coverage 31/42,
repeat stability 8/10, order consistency 8/10 and real-over-silence 2/10 fail.
Identity 9/10, silence 10/10, corruption 2/2 and leakage 20/20 pass. All nine
applicable gates are independently recounted from saved raw responses and the
sanitized artifact. Full terminal resume leaves all 102 manifests unchanged;
summary recomputation is identical and the exact failed receipt blocks final
inference. 121 judging tests pass. [Final evidence](../experiments/2026-11-06-moss-structured-judge.md).

PR #49 contains the completed remediation and no-go evidence, ready for review,
open/unmerged. Issue #48 stays open until merge. Future quality remediation needs
a separately versioned development change and fresh full pilot; do not tune this
profile on pilot outcomes. TASK-021 remains gated and no model is adopted.
