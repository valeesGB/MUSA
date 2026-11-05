# TASK-003: Define retrieval query, result, and artifact contracts

| Field | Value |
| --- | --- |
| ID | TASK-003 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#3](https://github.com/valeesGB/MUSA/issues/3) |
| GitHub milestone | [RM-001 M1: Audit and contracts](https://github.com/valeesGB/MUSA/milestone/1) |
| GitHub labels | `roadmap:rm-001`, `area:contracts` |
| Dependencies | [TASK-001](TASK-001-catalog-audit.md) |

## Objective

Define retrieval query, result, and artifact contracts for RM-001 milestone 1.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Inspect audited schemas and proposed defaults; decide and document the contract.
2. Implement validated types and representative valid/invalid JSON examples.
3. Verify round trips, invalid inputs and artifact misalignment rejection.

## Deliverables

- Inspect audited schemas and proposed defaults; decide and document the contract.
- Implement validated types and representative valid/invalid JSON examples.
- Verify round trips, invalid inputs and artifact misalignment rejection.

## Acceptance criteria

- [ ] Validated Python types and JSON examples cover English text, role, BPM target/tolerance, exact key, acoustic bounds and top_k, including invalid inputs.
- [ ] Results expose IDs, relative paths, ranks, component/fused scores, descriptor and label provenance, and constraint diagnostics.
- [ ] Artifact schemas validate ordered sample IDs, hashes, feature/embedding alignment, manifests and portable paths.
- [ ] Adopted defaults, missing-value rules, tempo options and deterministic tie-breaking are documented as decisions rather than assumed roadmap settings.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then inspect audited schemas and proposed defaults; decide and document the contract.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.
