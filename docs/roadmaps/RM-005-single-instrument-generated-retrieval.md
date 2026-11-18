# RM-005: Single-instrument generated sample retrieval

| Field | Value |
| --- | --- |
| ID | RM-005 |
| Status | completed |
| Transition PR | [#107](https://github.com/valeesGB/MUSA/pull/107) (open against main) |
| Integration PR | [#113](https://github.com/valeesGB/MUSA/pull/113) (open against main) |
| GitHub tracker | [#101](https://github.com/valeesGB/MUSA/issues/101) |
| Created | 2026-11-18 |
| Updated | 2026-11-18 |
| Supersedes | none |
| Replaced by | none |

## Goal and completion criteria

Measure how well an audio retriever finds artificially generated samples for
single-instrument queries. Deliver a reproducible generation ledger, an
independent automatic assessment feasibility result, and retrieval metrics
with explicit label provenance and coverage.

## Scope and requirements

- Generate new artificial audio samples. Each prompt requests one instrument
  and explicitly refers to an audio sample. Each retrieval query targets one instrument.
- Use the approved template `An audio sample featuring a single instrument: {instrument}.`
  with canonical instrument names. A drum kit is one instrument class. Chords
  and multiple notes from the same instrument are valid.
- Fix duration and other generator controls in the configuration. The prompt
  has no tempo, genre, looping or production-style constraint.
- Keep the existing 192-sample release as prior evidence. The core experiment
  uses the new set. The proposed workflow is automatic-only.

## Assumptions, proposed defaults, and open questions

- Proposed pilot: piano, acoustic drum kit, electric bass and acoustic guitar.
  Use 24 shared seed IDs per instrument, for 96 planned attempts. Split seed IDs
  into eight development and 16 held-out IDs before generation. Each split must
  contain all four targets. Keep exact duplicates and derived variants together
  and flag split conflicts before scoring.
- Use the existing pinned Stable Audio 3 Medium runner and ten-second target
  if the protocol preflight confirms access and resource bounds. Freeze checkpoint,
  decoding settings, seed schedule, query wording, assessor, and acceptance rules
  before any held-out run. TODO: confirm compute budget and reference asset rights.
- Use three proposed query phrasings per class, including the bare name and
  two natural phrases absent from generation prompts. Freeze them prospectively.
- Proposed primary retriever: existing CLAP audio-text dense search. Compare
  with a seeded random ranking and an exact instrument-metadata lookup as a
  prompt-label reference. Exclude prompt text, target labels and filenames from
  the audio-only index and retrieval inputs.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Freeze protocol | Select classes, splits, settings, query bank, resource caps and evaluation gates | Versioned inputs and caps verified | [TASK-046](../tasks/TASK-046-single-instrument-protocol.md) |
| 2 | Build the pilot | Add instrument-focused contracts, then generate the split | All planned attempts reconciled by identity and state | [TASK-047](../tasks/TASK-047-single-instrument-contracts.md) → [TASK-048](../tasks/TASK-048-single-instrument-generation.md) |
| 3 | Validate assessor | Calibrate an independent instrument scorer using explicit references and evaluate held-out controls | Field dispositions and class-specific assessor coverage recorded | [TASK-049](../tasks/TASK-049-single-instrument-assessment.md) |
| 4 | Evaluate retrieval | Run baselines and publish replayable metrics | Ranked outputs, eligible denominators and domain limits verified | [TASK-050](../tasks/TASK-050-single-instrument-retrieval.md) |

## Interfaces and behavior

- **Request and attempt:** canonical instrument ID, exact prompt, template and
  generator revision, seed, split, state, and audio hash and format when available.
- **Assessment:** clip ID and hash, assessor revision, candidate scores, thresholds,
  reference domain and state. Use accepted, ambiguous, unavailable or unsupported.
  Record additional-instrument evidence separately if the assessor supports it.
- **Query and result:** query ID, instrument target, query phrase, split and ranked
  audio IDs, hashes and scores. Store expected labels outside retriever inputs.

## Validation strategy

1. Measure generation and decode yield for all attempts by instrument and split.
   Preserve ambiguous, mismatched and failed attempts. Index all usable audio so
   the assessor cannot turn retrieval into a search over an easy subset.
2. Assess instrument identity on independently sourced, labeled controls.
   Consider a frozen instrument tagger distinct from the retriever. Include
   target classes, out-of-set instruments and mixtures. Hold out compositions
   and source assets across calibration and reference evaluation. Choose
   thresholds on development controls and report per-class precision, recall
   and coverage on held-out controls. TODO: confirm references and the gate.
3. Report macro and per-class precision@5 and recall@5 against prompt targets
   for all usable held-out clips. For assessor-supported checks, report the
   number of known matches, known nonmatches and unknowns within the original
   top five. Include judged-result coverage and lower/upper precision bounds
   that treat unresolved results as either nonmatches or matches. Keep query
   variants together when interpreting results. If the assessor fails its
   reference gate, report prompt-target retrieval and the failed feasibility
   check. Single-instrument intent and assessor agreement remain separate from
   independently verified source membership of generated audio.
4. Save hashes, split membership, exact commands, score outputs and replay checks
   in a dated experiment note. Keep audio in local data storage.

## Related memory

[Confirmed scope](../context.md), [generated release design](../design/generated-release-v1.md),
[Archived RM-004 execution evidence](https://github.com/valeesGB/MUSA/blob/archive/rm-004-2026-11-18/docs/experiments/2026-11-18-automatic-evaluation.md),
and [retrieval reproduction guide](../design/retrieval-reproduction-v1.md).

## Outcomes and integration

- TASK-046 froze the approved [protocol](../evaluation/single-instrument-protocol-v1.md).
- TASK-047 verified the instrument-focused evidence contracts.
- TASK-048 generated 96 usable clips, including 64 held-out, with no cross-split
  PCM collisions. See the [generation audit](../experiments/2026-11-18-single-instrument-generation.md).
- TASK-049 found all four assessor gates unsupported under the approved
  reference eligibility rules. Every generated clip retains an unresolved
  instrument judgment.
- TASK-050 verified 36 full rankings and replayed the
  [published retrieval evidence](../experiments/2026-11-18-single-instrument-retrieval.md).
  CLAP macro precision@5 was 0.95 and recall@5 was 0.296875 against prompt intent.

Implementation and evidence await integration review. Review the transition and
task PRs in order so each linked issue closes through its own PR.

## Follow-up

[TASK-051](../tasks/TASK-051-rm005-retrieval-alternatives.md) compares three
additional systems on the frozen pilot. [TASK-052](../tasks/TASK-052-rm005-expanded-retrieval.md)
doubles the held-out corpus and reruns the comparison.

## Change history

- 2026-11-18: Registered the single-instrument experiment draft.

- 2026-11-18: Activated at the user’s direction after RM-004 retirement.

- 2026-11-18: Completed the approved pilot and submitted the task PRs.
