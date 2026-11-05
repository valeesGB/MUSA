# TASK-001: Audit FSLD catalogs and annotation provenance

| Field | Value |
| --- | --- |
| ID | TASK-001 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | todo |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| Dependencies | none |

## Objective

Produce the reproducible library audit required by RM-001 milestone 1, so that
retrieval filters and automatic evaluation distinguish annotations, inferred
labels, and missing or uncertain values. Query/result contracts are a separate
follow-up within that milestone.

## Prerequisites and constraints

- Use both local FSLD catalogs, shared metadata/annotations, and verified audio;
  see the [download notes](../experiments/2026-11-05-fsld-download.md).
- Preserve raw audio and annotations. Do not equate successful file verification
  with annotation correctness.
- Audit source behavior before changing consensus rules or regenerating catalogs.
  Document unsupported interpretations as TODO rather than inventing ground truth.

## Implementation steps

1. Inspect schemas, annotation consolidation, role mapping, sampling, and proxy/full
   catalog construction; trace each catalog label back to its source.
2. Add a repeatable audit command covering row counts, file resolution, hash/ID
   consistency, duplicate audio, proxy/full overlap, missing fields, role origin,
   and key formatting. Reuse existing download verification where appropriate.
3. Compare actual consolidation with documented rules, including tempo agreement,
   instrument voting, and key/mode selection; report disagreements and uncertainty.
4. Define how source IDs and per-field provenance are retained; document eligible
   evaluation subsets separately from the complete searchable library.
5. Resolve code/documentation discrepancies with evidence, adding focused behavior
   tests for any corrected implementation. Record durable choices in decisions.

## Deliverables

- Repeatable audit command and local machine-readable report.
- Concise experiment note with command, inputs, revision, counts, findings,
  limitations, and provenance/evaluation-subset policy.
- Necessary focused corrections and verification evidence, if discrepancies are found.

## Acceptance criteria

- [ ] Both catalogs are audited; reported counts are measured and reproducible.
- [ ] Duplicate audio and proxy/full identity consistency are explicitly reported.
- [ ] Missing BPM/key and annotated versus inferred roles are quantified.
- [ ] Consolidation/documentation discrepancies are resolved or explicitly recorded
  as unresolved limitations that exclude affected fields from ground-truth evaluation.
- [ ] Source ID and label provenance are traceable, with eligible evaluation
  subsets distinguished from the searchable library.
- [ ] Commands, outcomes, and any correction tests are linked as verification evidence.

## Verification evidence

Not started. Existing dataset integrity checks are background evidence only;
they do not satisfy this task's annotation audit criteria.

## Blockers and next action

- Blockers: none known for beginning the audit.
- Next action: inspect catalog construction and measure annotation coverage on
  both catalogs, then implement the repeatable audit.

## Related files and memory

- [Schemas](../../src/musa/data/schemas.py), [annotation loader](../../src/musa/data/fsld_loader.py),
  [sampler](../../src/musa/data/sampler.py), [catalog](../../src/musa/data/catalog.py),
  [pipeline](../../src/musa/data/pipeline.py).
- [Dataset verification](../../scripts/verify_fsld_datasets.py).
- [Dataset specification](../datasets/fsld.md) and [decisions](../decisions.md).
- [Dataset index](../datasets/index.md). TODO: reconcile the historical 9,455-loop
  description with the recorded 9,486 WAV files as part of the count/provenance audit.

## Change history

- 2026-11-05: Created the first actionable task; audit execution remains pending.
- 2026-11-05: Updated navigation and linked the historical count discrepancy;
  audit status and acceptance evidence remain unchanged by the documentation migration.
