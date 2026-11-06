# TASK-023: Evaluate newer open-weight audio judges

| Field | Value |
| --- | --- |
| ID | TASK-023 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | in_progress |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | TASK-019, TASK-020 |
| GitHub issue | [#48](https://github.com/valeesGB/MUSA/issues/48) |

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

- [ ] Exact identities, access/license/resource audit and runtime lock recorded.
- [ ] Native pointwise/pairwise acceptance or explicit input/resource blockers recorded.
- [ ] Strict output/channel binding, malformed/missing input, timeout and cache/resume verified.
- [ ] Eligible candidates receive fresh frozen controls and exact gate evidence; unavailable candidates stay pending.
- [ ] Experiment, task/registry, roadmap/status and PR delivery record outcomes and limitations.

## Verification evidence

Initial source/resource audit: two free RTX A6000 GPUs (~48 GiB each), 224 GiB
available host RAM and ~1 TiB disk free. Pinned Qwen3-Omni weight files total
63,440,997,640 bytes, requiring explicit multi-GPU sharding for BF16. Isolated
`requirements/omni.lock` initially matches the tested native Transformers 5.6.0 /
Torch 2.6.0 dependency set; actual generation acceptance is pending.

## Blockers and next action

- No Qwen download/access blocker. Model quality and actual allocation are untested.
- Step-Audio-R1 is gated; do not accept third-party identity-sharing terms automatically.
- Next: Qwen native development checks, then music-specialized candidate assessment.

## Related files and memory

[Prior pilot](TASK-020-judge-pilot.md), [matrix](../evaluation/judge-survey-v1.md),
[task registry](index.md), [candidate audit](../evaluation/judge-open-candidates-v2.md), [decisions](../decisions.md).

## Change history

- 2026-11-06: User authorized newer open-model execution and added three repositories for assessment.
