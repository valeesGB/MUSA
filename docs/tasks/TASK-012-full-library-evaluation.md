# TASK-012: Extract, index, and evaluate the full FSLD library

| Field | Value |
| --- | --- |
| ID | TASK-012 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | in_progress |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#12](https://github.com/valeesGB/MUSA/issues/12) |
| GitHub milestone | [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) |
| GitHub labels | `roadmap:rm-001`, `area:data`, `area:embeddings`, `area:evaluation` |
| Dependencies | [TASK-011](TASK-011-proxy-evaluation.md) |

## Objective

Extract, index, and evaluate the full FSLD library for RM-001 milestone 5.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Run frozen extraction and indexing over the audited full catalog.
2. Verify completeness, failures and portable artifact alignment.
3. Repeat the frozen evaluation and document any deviations and comparability limits.

## Deliverables

- Run frozen extraction and indexing over the audited full catalog.
- Verify completeness, failures and portable artifact alignment.
- Repeat the frozen evaluation and document any deviations and comparability limits.

## Acceptance criteria

- [ ] The audited full library uses the frozen proxy pipeline with portable, resumable extraction artifacts.
- [ ] Completeness, failures, ID alignment, hashes and imported artifact validity are reported.
- [ ] The same benchmark configurations and outputs are produced for the full library.
- [ ] Any deviations from proxy settings are explained, versioned and assessed for comparability.

## Verification evidence

Not started. Issue decomposition is planning evidence only; record commands,
outcomes and dated experiment links before checking acceptance boxes.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then run frozen extraction and indexing over the audited full catalog.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Detailed resolution plan — 2026-11-05

1. Preflight the immutable audited 9,486-member full catalog, sample manifest,
   every full audio SHA-256, frozen checkpoint and resources; save machine-readable
   evidence before accepting extraction. Preserve original inputs.
2. Reuse the adopted TASK-004 numerical cache and TASK-006 encoder unchanged.
   Extract full descriptors and cuda:0 embeddings into separate full outputs, with
   one process/thread policy recorded, atomic resumable caches and explicit audio root.
   Extraction may precede TASK-011 acceptance because numerical settings are already
   adopted; final indexing/evaluation and acceptance wait for verified TASK-011.
3. Coordinate resource use with TASK-011: pause extraction before its final timing.
   Integrate verified engine/benchmark revisions from the responsible agents.
4. Validate full completeness, failures, ordered IDs/hashes, every source hash again,
   copied-bundle load and CPU encoder compatibility. Repeat extraction for cache
   evidence. Preserve portable artifact paths and record exact commands/environment.
5. Run exactly the frozen TASK-011 configurations, queries and timing procedures on
   full membership with no tuning. Save machine-readable reports and compare settings,
   annotation eligibility denominators and limitations; disclose every deviation.
6. Update experiment/index/task/registry/status only with observed evidence. Run
   appropriate tests, commit/push the scoped branch and open a linked PR against main
   (`Closes #12`), retaining open issue and unmerged review state.

Pending dependency: verified TASK-011 pipeline and parent scaling signal.
