# TASK-030: Implement resumable retrieval-candidate generation

| Field | Value |
| --- | --- |
| ID | TASK-030 |
| Parent roadmap | [RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md) |
| Status | blocked |
| Created | 2026-11-07 |
| Updated | 2026-11-09 |
| Dependencies | [TASK-029](TASK-029-synthetic-contracts.md) |
| Enables | [TASK-032](TASK-032-synthetic-pilot.md) |
| Milestone | M3 |
| GitHub issue | [60](https://github.com/valeesGB/MUSA/issues/60) |

GitHub dependencies: [TASK-029](https://github.com/valeesGB/MUSA/issues/59). Enables: [TASK-032](https://github.com/valeesGB/MUSA/issues/62).

## Objective

Implement M3 generation against the frozen role-intent and retrieval-coverage specifications without turning requested attributes into labels.

## Prerequisites and constraints

Follow the [redesigned roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[engine contract](../design/engine-cli-v1.md) and [benchmark definitions](../../benchmarks/v1/protocol.md).
The user authorized implementation with Stable Audio 3 Medium and bounded smoke.
TASK-028 has frozen the [48-attempt protocol](../evaluation/generated-audio-protocol-v1.md); full collection remains TASK-032.
Preserve existing studies/artifacts and final-evaluation gates.

## Implementation steps

1. Verify source/checkpoint access, license, local compatibility and runtime for the selected generator before use; the old named suggestion was never adopted.
2. Pin the isolated uv environment and implement fixed-budget attempts, atomic outputs and provenance-bound resume.
3. Run bounded real smoke and interruption/resume checks; retain prompts only in generation provenance, outside retrieval metadata.

## Deliverables

- Isolated locked uv environment, verified generator identity, resumable attempt runner and bounded smoke evidence for the frozen retrieval-oriented matrix.

## Acceptance criteria

- [ ] Verify and pin actual source/checkpoint/runtime/access and document licensing before smoke; no unverified named model requirement.
- [x] Preserve attempts, seeds, requested role/tempo/instrument, prompts, settings, hashes, timings and errors separately from catalog/evaluation annotations.
- [x] Verify interruption/resume without duplicate or silently replaced attempts and without promoting requested role/key/tempo to observed labels.

## Verification evidence

Runner/CLI and isolated runtime are implemented. [Dated verification](../experiments/2026-11-09-audio-generation.md)
records offline interruption/failure/portability checks and a real FA2 CUDA kernel.
[Design](../design/audio-generation-v1.md) owns exact reproduction commands.
Real generation acceptance remains pending; checkpoint access is blocked.

## Blockers and next action

- Blockers: pinned weights/configuration and Gemma license return HTTP 401; no cached Hugging Face authentication. TASK-029/PR #75 is merged.
- Next action: configure authorized checkpoint access, review both licenses, retrieve the pinned snapshot and complete the separate five-request diagnostic smoke. Do not merge as accepted before real smoke evidence.

## Related files and memory

[Roadmap](../roadmaps/RM-003-synthetic-audio-benchmark.md), [task registry](index.md),
[context](../context.md), [decisions](../decisions.md),
[acoustic extractor specification](../design/acoustic-descriptors-v1.md),
[evaluation index](../evaluation/index.md), [dataset index](../datasets/index.md).
Register later substantive specifications in their owning indexes.

## Change history

- 2026-11-07: Created todo task under draft RM-003; no implementation evidence.
- 2026-11-08: Redesigned in place for MUSA retrieval alignment; prior execution
  assumptions superseded, ID/dependencies retained and acceptance remains unfulfilled.

- 2026-11-09: Implemented runner and CLI on `issue-60-audio-generation`; offline software and CUDA-kernel checks pass. Model smoke blocked by gated access; task remains blocked.

Delivery: [PR #77](https://github.com/valeesGB/MUSA/pull/77), draft and unmerged
against `roadmap/rm-003-generated-audio`; #60 remains open pending access/smoke.
