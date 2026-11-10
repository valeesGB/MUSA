# RM-004: Automatic validation of generated-audio assessment

| Field | Value |
| --- | --- |
| ID | RM-004 |
| Status | active |
| Created | 2026-11-10 |
| Updated | 2026-11-10 |
| Supersedes | none; follows completed RM-003 |
| Replaced by | none |
| Planning PR | [PR #94](https://github.com/valeesGB/MUSA/pull/94) (merged 2026-11-10 into `dev/rm-004-automatic-evaluation`) |
| GitHub tracker | [#87](https://github.com/valeesGB/MUSA/issues/87) |

## Goal and completion criteria

Strengthen evaluation of the 192-clip generated dataset and its automatic assessors
without human listening. Establish what duration/tempo and CLAP comparisons can
support using machine-verifiable controls, audited reference provenance and frozen
robustness tests. Separate assessor behavior from descriptive prompt adherence.

- [ ] M1: Reference/resource audit accepted and evaluation protocol frozen.
- [ ] M2: Duration/tempo and CLAP reference/robustness evidence recorded.
- [ ] M3: Additional prompt requirements assessed automatically or explicitly unsupported.
- [ ] M4: Replayable evidence release with uncertainty and field-specific domain limits.

Completion requires honest, reproducible dispositions, not favorable scores.
Unsupported findings can satisfy a scoped feasibility check only with concrete
evidence; they never count as successful musical validation.

## Scope and requirements

- Confirmed: automatic-only evaluation. No human listening sessions, participant
  recruitment, new manual listening labels or listening-based adjudication.
- Preserve RM-003 originals, prompt-derived labels, frozen inputs, histories,
  unconditional classifier abstention and null validation receipts. Add versioned
  sidecars; reuse integrity checks rather than building a second audit pipeline.
- Prioritize deterministic timing and controlled rendered material. Audit source
  metadata and any existing annotations before eligibility; no new listening is
  needed to execute this roadmap. Construction metadata is not automatically
  perceptual ground truth, especially for role, timbre, mixtures and ambiguous beat.
- Distinguish controlled-reference accuracy, reference-domain generalization,
  robustness and model agreement. Generator requests and agreement between automatic
  methods cannot establish independent generated-domain musical accuracy.
- Evaluate additional requested properties: no vocals, isolated part and technical
  usability; assess loop continuity only as an explicit application diagnostic.
  Unsupported checks stay unresolved. No invented key requirement.
- No original regeneration, training, production retrieval changes, classifier-label
  promotion, threshold adoption from existing outcomes or public audio redistribution.
- TASK-039 is cancelled and excluded. This roadmap uses new permanent task IDs.

## Assumptions, proposed defaults, and open questions

- Reuse pinned Librosa and CLAP baselines and all existing 192-clip evidence.
- Proposed controls: timed click/rhythmic signals, sustained/ambiguous examples,
  MIDI renderings and known mixtures; reference source/renderer choice is TODO.
- Proposed CLAP diagnostics: all eight timbres, frozen distractors/paraphrases,
  transformations and mixtures, in addition to current restricted comparisons.
- TODO: eligible sources, licenses, sizes, compute budget, split grouping, metrics,
  tolerances and uncertainty method. TASK-040 audits; TASK-041 freezes them before
  new evaluation. No model or dataset is adopted by this planning document.
- Existing generated outcomes have already been inspected. Treat their reanalysis
  as descriptive; reserve independent held-out reference material before tuning.
- Without independently known generated characteristics, musical assessor accuracy
  on these 192 clips may remain unresolved. Do not replace missing truth with votes.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | M1: References and protocol | Source/resource audit and frozen evaluation | Provenance, eligibility, splits, controls, metrics and resource bounds fixed | TASK-040 → TASK-041 |
| 2 | M2: Assessor evidence | Controlled timing tests and CLAP challenges | Per-method results and domain limits, including unsupported cases | TASK-041 → TASK-042, TASK-043 |
| 3 | M3: Prompt requirements | Automatic isolation/vocal/artifact/loop diagnostics | Every requirement has evidence or a concrete unresolved disposition | TASK-041 → TASK-044 |
| 4 | M4: Evidence release | Additive reports, uncertainty and replay | Reproducible results with source preservation and honest field dispositions | TASK-042, TASK-043, TASK-044 → TASK-045 |

## Interfaces and behavior

Frozen reference/control manifest + frozen protocol + immutable original release →
versioned assessment outputs → per-field reference/robustness/adherence report.
Bind every output to source audio hashes, reference provenance, split, exact method,
configuration and implementation. Retain all failures, unknowns, mixtures, ties
and abstentions. Reports must not silently filter unsupported examples or conflate
available comparisons with correct labels.

## Validation strategy

1. Verify control construction and reference eligibility independently of assessed
   predictions; partition related sources/renderings before evaluation.
2. Test expected numerical behavior, failure/unknown handling, joins and replay.
3. Evaluate controlled duration/tempo accuracy and CLAP reference performance only
   for eligible fields; separate prior sensitivity and robustness experiments.
4. Report generated comparisons by condition, role, timbre, tempo, template and seed.
   Retain matched A/B pairs; use protocol-frozen grouping for uncertainty rather
   than assuming 192 unrelated observations.
5. Verify unchanged original release bytes, deterministic reports and relevant
   `uv run pytest` checks. Save commands and measured evidence in registered
   experiment notes. No new result is claimed by roadmap registration.

## Related memory

[Context](../context.md), [decisions](../decisions.md), [status](../status.md),
[task registry](../tasks/index.md),
[completed RM-003](RM-003-synthetic-audio-benchmark.md),
[coherence semantics](../design/prompt-coherence-v1.md),
[release observations](../experiments/2026-11-09-expanded-release.md).

## Progress and next action

Planning [PR #94](https://github.com/valeesGB/MUSA/pull/94) is merged into
`dev/rm-004-automatic-evaluation`. [TASK-040](../tasks/TASK-040-automatic-reference-audit.md)
is complete: the existing release was verified and the
[reference inventory](../evaluation/automatic-reference-inventory-v1.md) plus
resource estimates are registered. Role/timbre/key/isolation/no-vocals/perceptual
quality and generated-domain accuracy remain unsupported. TASK-041 is next and
must freeze eligible fields, controls/renderers, acquisition, sample sizes,
grouping, metrics, budget and pins. TASK-039 remains cancelled; no listening
preparation is a dependency. [PR #95](https://github.com/valeesGB/MUSA/pull/95)
is open for review; issue #88 stays open.

## Change history

- 2026-11-10: User requests merging completed RM-003 and a separate roadmap to
  strengthen evaluation without human listening; explicitly removes TASK-039.

- 2026-11-10: User selects `dev/rm-004-automatic-evaluation` as the integration target for planning PR #94 and later task PRs. Final main integration requires a separate PR.
- 2026-11-10: Planning PR #94 merged. TASK-040 reference/resource audit completed
  with existing-release verification, machine inventory/estimates and unsupported
  perceptual fields explicit; [PR #95](https://github.com/valeesGB/MUSA/pull/95)
  is open for review. TASK-041 protocol freeze is next.
