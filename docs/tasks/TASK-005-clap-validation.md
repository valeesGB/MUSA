# TASK-005: Validate CLAP on the external GPU and freeze encoder settings

| Field | Value |
| --- | --- |
| ID | TASK-005 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | blocked |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#5](https://github.com/valeesGB/MUSA/issues/5) |
| GitHub milestone | [RM-001 M3: Dense retrieval](https://github.com/valeesGB/MUSA/milestone/3) |
| GitHub labels | `roadmap:rm-001`, `area:embeddings` |
| Dependencies | [TASK-003](TASK-003-retrieval-contracts.md) |

## Objective

Validate CLAP on this workstation’s two RTX A6000 GPUs and freeze encoder settings
for RM-001 milestone 3. The user-approved execution plan replaces the previously
unspecified external environment; one GPU is sufficient for inference.

## Prerequisites and constraints

TASK-003 is complete. RM-001 is active; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Inspect external GPU capabilities and candidate CLAP checkpoint requirements.
2. Run reproducible text/audio smoke tests and document adopted settings.
3. Export a manifest and verify local text-encoder compatibility.

## Deliverables

- Inspect external GPU capabilities and candidate CLAP checkpoint requirements.
- Run reproducible text/audio smoke tests and document adopted settings.
- Export a manifest and verify local text-encoder compatibility.

## Acceptance criteria

- [ ] Checkpoint identity, environment, dependencies and preprocessing are recorded from the external GPU smoke test.
- [ ] English text and audio encoding smoke tests verify dimensions, finite values and normalization policy.
- [ ] A portable manifest captures encoder settings, sample identity and compatibility requirements for local query encoding.
- [ ] Checkpoint and preprocessing choices are justified with evidence; unresolved compatibility is recorded explicitly.

## Verification evidence

127 tests pass; two independent CPU smoke exports and separate-process CPU query
verification have maximum vector difference `0.0`. Implementation and CPU checks: see the [experiment record](../experiments/2026-11-05-clap-validation.md)
and [candidate settings](../design/clap-candidate-v1.md). GPU and CPU/GPU acceptance
remain pending; no acceptance boxes are checked on tooling evidence alone.

## Blockers and next action

- Blocker: workstation GPU readiness is unavailable; user cannot reboot now.
- Next action: after workstation readiness is restored, run two real GPU smoke
  commands, compare exported vectors, then run separate-process CPU compatibility.
  Keep checkpoint adoption and all GPU acceptance pending until measured.
- Delivery: [PR #17](https://github.com/valeesGB/MUSA/pull/17) is open as a draft against `main`;
  GPU acceptance is pending, review readiness has not been requested, and it is
  unmerged. `Closes #5` is included; issue #5 remains open. Do not merge.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

- 2026-11-05: Began authorized execution on a branch from updated main; optional
  pinned CLAP environment, deterministic wrapper, smoke/export and CPU validation
  implemented. Workstation replaces external GPU; GPU acceptance remains pending.
