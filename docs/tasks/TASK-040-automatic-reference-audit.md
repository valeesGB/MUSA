# TASK-040: Audit machine-verifiable assessment references

| Field | Value |
| --- | --- |
| ID | TASK-040 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | todo |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | none |
| GitHub issue | [#88](https://github.com/valeesGB/MUSA/issues/88) |
| Milestone | M1 |

## Objective

Audit automatically usable controls and reference sources before choosing datasets, renderers or additional models.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This is planned work;
no acquisition, rendering, new model inference or experiment is performed by
registration. No human listening, annotation collection or listening-based review.
Preserve original release bytes, prompt labels, abstentions and null receipts.
Reference suitability, numerical tolerances and runtime remain TODO until TASK-041.

## Implementation steps

1. Inventory current duration/BPM/CLAP implementations, exact inputs and existing evidence; reuse RM-003 integrity checks.
2. Audit deterministic click/rhythmic and MIDI-rendered controls, documented source/instrument metadata and any external references. Record licenses, availability, provenance, domain coverage, uncertainty and contamination risk.
3. Distinguish instrument identity from musical function: a MIDI program does not prove an acoustic timbre or perceived role. Define which characteristics can be established without listening.
4. Propose feasible sample sizes, renderers, instrument coverage, held-out grouping, runtime and storage budgets. Leave unsupported fields explicit; no listener collection or model selection by assumption.

## Deliverables

- Versioned task outputs with provenance and reproducible commands.
- Registered design/evaluation and experiment notes as appropriate; large audio outside Git.

## Acceptance criteria

- [ ] A registered reference inventory identifies independently verifiable fields and concrete limitations.
- [ ] Every proposed source has an access/license/provenance disposition; no unavailable source is treated as acquired.
- [ ] Resources and decisions needed for protocol freeze are enumerated.

## Verification evidence

Not started. Planning published in [PR #94](https://github.com/valeesGB/MUSA/pull/94), open/unmerged against `dev/rm-004-automatic-evaluation`.
No new measurements, reference availability or accuracy claimed.

## Blockers and next action

- Prerequisites: none; reference/resource choices remain unconfirmed until audit/freeze.
- Next action: follow the implementation steps after dependencies are accepted.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.
