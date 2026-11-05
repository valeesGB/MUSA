# TASK-003: Define retrieval query, result, and artifact contracts

| Field | Value |
| --- | --- |
| ID | TASK-003 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#3](https://github.com/valeesGB/MUSA/issues/3) |
| GitHub milestone | [RM-001 M1: Audit and contracts](https://github.com/valeesGB/MUSA/milestone/1) |
| GitHub labels | `roadmap:rm-001`, `area:contracts` |
| Dependencies | [TASK-001](TASK-001-catalog-audit.md) |

## Objective

Define retrieval query, result, and artifact contracts for RM-001 milestone 1.

## Prerequisites and constraints

TASK-001 is complete and PR #14 merged. RM-001 is active; this task adopts
only the defaults recorded in the contract and decisions.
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

- [x] Validated Python types and JSON examples cover English text, role, BPM target/tolerance, exact key, acoustic bounds and top_k, including invalid inputs.
- [x] Results expose IDs, relative paths, ranks, component/fused scores, descriptor and label provenance, and constraint diagnostics.
- [x] Artifact schemas validate ordered sample IDs, hashes, feature/embedding alignment, manifests and portable paths.
- [x] Adopted defaults, missing-value rules, tempo options and deterministic tie-breaking are documented as decisions rather than assumed roadmap settings.

## Verification evidence

Implemented [public contracts](../../src/musa/retrieval/contracts/__init__.py),
[specification](../design/retrieval-contracts-v1.md), twelve valid/invalid JSON fixtures
and a reproducible local adapter verification script. [Acceptance evidence](../experiments/2026-11-05-retrieval-contracts.md):
92 tests pass; 9,486 canonical samples preserve 400 proxy/9,486 full memberships,
ten role differences and seven distinct-ID duplicate-byte groups. All 9,886 audio
copies match audited hashes. Manifest/table round trips and generated schemas pass;
invalid numeric, path, rank, provenance, hash and alignment cases reject.
No retrieval performance is claimed.

## Blockers and next action

- Blockers: none. Implementation acceptance is complete; PR #15 merged on 2026-11-05.
- Next action: continue TASK-004, TASK-005 and TASK-010.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: PR #15 merged; issue #3 closed, prerequisite available on main.
- 2026-11-05: Implemented and verified all acceptance criteria; published in PR #15, open for review.
- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Pull request publication

Implementation commit `586df89` is pushed on `issue-3-retrieval-contracts`.
[PR #15](https://github.com/valeesGB/MUSA/pull/15) targets `main`, includes `Closes #3`,
and merged on 2026-11-05. Issue #3 is closed. The merge was already complete
when TASK-004 began; the descriptor delivery branch starts from merged `main`.
