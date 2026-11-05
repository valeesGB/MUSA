# TASK-005: Validate CLAP on the external GPU and freeze encoder settings

| Field | Value |
| --- | --- |
| ID | TASK-005 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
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

- [x] Checkpoint identity, environment, dependencies and preprocessing are recorded from the external GPU smoke test.
- [x] English text and audio encoding smoke tests verify dimensions, finite values and normalization policy.
- [x] A portable manifest captures encoder settings, sample identity and compatibility requirements for local query encoding.
- [x] Checkpoint and preprocessing choices are justified with evidence; unresolved compatibility is recorded explicitly.

## Verification evidence

All four acceptance criteria are met in the [GPU experiment](../experiments/2026-11-05-clap-gpu-validation.md):

- Both RTX A6000 GPUs enumerate and pass CUDA allocation/computation.
- Two independent GPU exports validate audio/text dimensions, finite values and
  unit norms; within/across-run maximum differences are `0.0`.
- Fresh and separate-process CPU query checks, including a copied portable
  bundle, pass with maximum GPU/CPU difference `1.30385160446167e-07`.
- Both v1 manifests and identity/hash alignment validate; exact pinned settings,
  environment, tokenizer and source fingerprints are recorded. All 127 tests pass.

[Encoder settings](../design/clap-candidate-v1.md) are adopted for TASK-006;
semantic quality and retrieval performance remain unmeasured.

## Blockers and next action

- Blockers: none for TASK-005 acceptance.
- Next action: review PR #17, then continue TASK-006 full-proxy extraction and
  exact dense retrieval using the adopted settings; do not start it in this task.
- Delivery: [PR #17](https://github.com/valeesGB/MUSA/pull/17) is open for review
  against `main`, unmerged, with `Closes #5`. Issue #5 remains open until merge;
  do not merge without the user's request.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

- 2026-11-05: Began authorized execution on a branch from updated main; optional
  pinned CLAP environment, deterministic wrapper, smoke/export and CPU validation
  implemented. Workstation replaces external GPU; GPU acceptance remains pending.

- 2026-11-05: GPU readiness restored; both independent GPU runs, CPU compatibility
  and portable artifact checks passed. Adopted settings; acceptance complete.
