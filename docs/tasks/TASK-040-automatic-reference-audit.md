# TASK-040: Audit machine-verifiable assessment references

| Field | Value |
| --- | --- |
| ID | TASK-040 |
| Parent roadmap | [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md) |
| Status | done |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Dependencies | none |
| GitHub issue | [#88](https://github.com/valeesGB/MUSA/issues/88) |
| Milestone | M1 |

## Objective

Audit automatically usable controls and reference sources before choosing datasets, renderers or additional models.

## Prerequisites and constraints

Read the owning roadmap and its linked RM-003 evidence. This audit is complete;
no acquisition, rendering, new model inference or experiment was performed.
No human listening, annotation collection or listening-based review. Original
release bytes, prompt labels, abstentions and null receipts are preserved.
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

- [x] A registered reference inventory identifies independently verifiable fields and concrete limitations.
- [x] Every proposed source has an access/license/provenance disposition; no unavailable source is treated as acquired.
- [x] Resources and decisions needed for protocol freeze are enumerated.

## Verification evidence

Completed 2026-11-10. Planning [PR #94](https://github.com/valeesGB/MUSA/pull/94) is merged into `dev/rm-004-automatic-evaluation`.
The existing local release was verified with its verifier: 192 usable attempts,
4,258 checksummed files, 692,252,059 bytes, inference-free replay, unchanged
`checksums.json` before/after, measured replay 37.439 s. The
[reference inventory](../evaluation/automatic-reference-inventory-v1.md) and
[machine-readable artifacts](../experiments/artifacts/reference-audit-v1/inventory.json)
record 17 source dispositions, 7 proposed controls, 21 verifiable fields,
10 protocol-freeze decisions and resource estimates (240 new control clips;
414.6 MB new storage without FluidSynth; 1,800 s CPU budget; no GPU).
[Experiment evidence](../experiments/2026-11-10-reference-audit.md) and the
[verification receipt](../experiments/artifacts/reference-audit-v1/verification.json)
record the full-release rehash. The default verifier is read-only; the canonical
full receipt is written only with explicit `--receipt`/`--checksums` paths, and
its `command` field records the actual `--full-release` mode. No new
acquisition, rendering, inference, listening or annotation collection occurred. Role, timbre, key, isolation,
no-vocals, perceptual loop quality and generated-domain accuracy remain
unsupported. [PR #95](https://github.com/valeesGB/MUSA/pull/95) is open for review
against `dev/rm-004-automatic-evaluation`; issue #88 stays open.

## Blockers and next action

- Prerequisites: none. Reference/resource choices remain unconfirmed until TASK-041 freeze.
- Next action: TASK-041 decides eligible fields, controls/renderer, external acquisition, sample sizes, grouping, metrics, budget and pins.

## Related files and memory

[Roadmap](../roadmaps/RM-004-automatic-assessment-validation.md), [task registry](index.md),
[reference inventory](../evaluation/automatic-reference-inventory-v1.md),
[audit experiment](../experiments/2026-11-10-reference-audit.md),
[inventory JSON](../experiments/artifacts/reference-audit-v1/inventory.json),
[resource estimates](../experiments/artifacts/reference-audit-v1/resource-estimates.json),
[coherence semantics](../design/prompt-coherence-v1.md),
[release evidence](../experiments/2026-11-09-expanded-release.md).

## Change history

- 2026-11-10: Registered automatic-only evaluation work at the user's request.
- 2026-11-10: Completed automatic reference/resource audit; verified the existing
  release, registered the inventory and estimates, and opened
  [PR #95](https://github.com/valeesGB/MUSA/pull/95) for review.
