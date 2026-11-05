# TASK-013: Publish reproducibility instructions and final retrieval report

| Field | Value |
| --- | --- |
| ID | TASK-013 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | in_progress |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#13](https://github.com/valeesGB/MUSA/issues/13) |
| GitHub milestone | [RM-001 M5: Evaluation and scaling](https://github.com/valeesGB/MUSA/milestone/5) |
| GitHub labels | `roadmap:rm-001`, `documentation`, `area:evaluation` |
| Dependencies | [TASK-012](TASK-012-full-library-evaluation.md) |

## Objective

Publish reproducibility instructions and final retrieval report for RM-001 milestone 5.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 is active; adopted
technical defaults are owned by the linked design and decision records.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Assemble runnable instructions and link versioned artifacts and reports.
2. Assess all roadmap completion criteria against evidence.
3. Verify commands and record limitations and remaining gaps without assuming success.

## Deliverables

- Assemble runnable instructions and link versioned artifacts and reports.
- Assess all roadmap completion criteria against evidence.
- Verify commands and record limitations and remaining gaps without assuming success.

## Acceptance criteria

- [ ] Documented commands cover extraction, GPU transfer, artifact validation, indexing, querying and evaluation.
- [ ] Both proxy/full reports, frozen configuration and benchmark versions are linked with limitations.
- [ ] Every RM-001 completion criterion is assessed against linked evidence or an explicit remaining gap.
- [ ] Instructions are checked against the implemented workflow; conclusions distinguish compliance, annotation evidence and unvalidated perceived relevance.

## Verification evidence

Draft verification on 2026-11-05 (no inference or timed work):

- The [registered workflow](../design/retrieval-reproduction-v1.md) covers all
  required command stages, with final M5 findings explicitly pending.
- `PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python scripts/validate_benchmark.py --benchmark benchmarks/v1`
  exits 0: both 14-request suites cover all seven categories; frozen version
  1.0.0 digest is `141431651e1ec983daa6b04e51416ca5a803b5bfbbd335fcbb490c158d4f6bf5`.
- `--help` exits 0 for `validate_retrieval_contracts.py`,
  `extract_acoustic_descriptors.py`, `extract_embeddings.py`, `retrieve.py`,
  `evaluate_retrieval.py` in the general environment. Source inspection confirms
  option names and generated artifact names. This verifies interfaces, not
  extraction/runtime results.
- Local Markdown targets in the workflow resolve; `git diff --check` passes.
  No LaTeX edits; no thesis build required.
- Read-only review of the current TASK-011 evaluator against the frozen
  protocol found no metric/ranking blocker for the unchanged-environment run.
  The workflow explicitly states process setup exclusions/cache limits and the
  requirement to keep the environment unchanged across resumed timed runs.
- Final TASK-011/012 evidence and final assessment remain pending. No acceptance
  boxes are checked on draft/interface evidence alone.

## Blockers and next action

- Blockers: prerequisite acceptance evidence is pending.
- Next action: complete dependencies, then assemble runnable instructions and link versioned artifacts and reports.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Detailed resolution plan — 2026-11-05

Saved before documentation changes. TASK-012 acceptance is a prerequisite for
final assessment; drafting runnable instructions can proceed while its run is pending.

1. Inspect implemented extraction, validation, import, CLI and frozen evaluator
   interfaces and their evidence owners. Preserve immutable shared source data.
2. Create and register a design note owning the complete reproduction workflow:
   isolated installation/model preparation outside timed runs, audited inputs,
   CPU descriptors, resumable GPU embeddings, checksummed transfer, import and
   CPU compatibility, exact in-memory indexing, Python/CLI querying and frozen
   A–D/D-no-BM25 proxy/full evaluation. Link versions and config hashes to owners.
3. Check help interfaces and lightweight frozen-input/link checks without
   competing with benchmark timing. Do not run extraction, inference, builds or
   benchmark jobs while existing timed work is active.
4. After TASK-011/012 final commits/evidence arrive, incorporate the final
   prerequisite branch; reconcile shared memory without reverting newer states.
   Add a report section assessing every roadmap milestone/goal against linked
   evidence or an explicit gap. Distinguish returned constraint compliance,
   conservative annotation agreement, coverage/failures/latency and unvalidated
   perceived relevance. Never invent results or infer missing acceptance.
5. Verify all local documentation targets and command interfaces, record actual
   checks, update task/registry/status/roadmap state only as evidence permits,
   commit and push the scoped work and open a PR against main with Closes #13
   and prerequisite PR links. Record open review state; do not merge/close issues.

Drafting blocker: final TASK-012 evaluation evidence is pending. No final
acceptance or completion claim is made until it arrives.
