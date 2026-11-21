# RM-007 · Controlled synthetic benchmark for music production retrieval

| Field | Value |
| --- | --- |
| ID | RM-007 |
| Status | completed |
| GitHub tracker | [#116](https://github.com/valeesGB/MUSA/issues/116) |
| Created | 2026-11-21 |
| Updated | 2026-11-21 |
| Supersedes | none |
| Replaced by | none |

## Goal and completion criteria

Use the same canonical English production prompt to drive a deterministic CPU
audio render, derive ground-truth labels automatically from the render recipe,
and query each retriever. A query counts as a hit at `k` if at least one of its
top-`k` results satisfies every requested attribute. Complete the roadmap when
the protocol freeze, audited 375-clip corpus, and artifact-only replayable
retrieval evaluation satisfy all three milestone gates.

## Scope and requirements

- Cross 25 dry profiles (`5` percussion loops, `4` percussion one-shots, `4`
  synth bass loops, `4` synth bass one-shots, `4` synth pluck loops, `4` synth
  pluck one-shots) with 5 production effects (`dry`, `hall_reverb`, `delay`,
  `low_pass`, `overdrive`) for 125 conditions.
- Vary tempo, key or pitch, groove, and production effect where applicable.
  Use development seed `300` and held-out seeds `301` and `302` for 375 WAVs
  total (`125` development, `250` held out).
- Synthesize one deterministic dry stem per `(profile_id, seed)` on CPU at
  `48 kHz` mono `FLOAT` WAV (`2` bars per loop, `2.5 s` per one-shot) using
  pinned NumPy/SciPy/`soundfile`, then derive all five effect variants with
  fixed frame counts.
- Compare CLAP, MuQ-MuLan Large, and CLaMP 3 SAAS on the common 250-clip
  held-out catalog alongside seeded random and exact-label reference rankings.
- Scope limit: this benchmark measures recipe-defined matches. Perceived
  realism remains unmeasured.

## Assumptions, proposed defaults, and open questions

- Reuse the pinned RM-005/RM-006 retrieval models (`CLAP`, `MuQ-MuLan Large`,
  `CLaMP 3 SAAS`), seeded random and exact-label references, and artifact-only
  replay discipline.
- The [frozen protocol](../evaluation/controlled-synthetic-protocol-v1.md) owns
  the 25 dry profiles, 125 canonical prompts, DSP recipes, seed splits, audit
  gates, and scoring rules.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Freeze the protocol | Version profiles, recipes, canonical prompts, splits, pins, and metrics | Checksummed inputs verified before rendering | [TASK-056](../tasks/TASK-056-controlled-synthetic-protocol.md) |
| 2 | Render and audit the corpus | Deterministic CPU dry-first synthesis, dev rerender/effect fixtures, and portable recipe ledger with local WAVs | All 375 attempts reconciled, hashes and frame counts verified, audit gates clear | [TASK-057](../tasks/TASK-057-controlled-synthetic-corpus.md) |
| 3 | Rank, report, and replay | Dev smoke tests, 250-clip held-out rankings, Hit@k/Recall@k/AP/effect-only AP reports, and artifact-only replay | Saved rankings reproduce all metrics, denominators, and plots without inference | [TASK-058](../tasks/TASK-058-controlled-synthetic-retrieval.md) |

## Interfaces and behavior

- **Prompt-to-recipe bijection:** Each of the 125 canonical English prompts
  uniquely selects its frozen render recipe and serves verbatim as the retrieval
  query text.
- **Retriever isolation:** Model adapters receive only query text and audio;
  recipes, structured attributes, and seeds remain in the evaluation manifest.

## Validation strategy

- Verify development rerender determinism and effect-specific DSP fixtures
  before held-out rendering; block comparison on missing renders, hash
  failures, frame-count mismatches, cross-split duplicates, or conflicting
  labels for identical audio.
- Lead with Hit@1/5/10 and Recall@1/5/10; report Precision@k, correct counts,
  complete-ranking AP, k-sweep plots (cutoffs 1, 5, 10 marked), matched-profile
  effect-only AP over all 10 candidates, per-effect summaries, same-seed
  win/tie/loss counts, and paired model differences.

## Related memory

[Project context](../context.md), [status](../status.md),
[decisions](../decisions.md),
[frozen protocol](../evaluation/controlled-synthetic-protocol-v1.md),
[RM-005](RM-005-single-instrument-generated-retrieval.md), and
[RM-006](RM-006-instrument-effect-retrieval.md).

## Progress and next action

- M1 ([TASK-056](../tasks/TASK-056-controlled-synthetic-protocol.md)) is
  verified and frozen in [PR #132](https://github.com/valeesGB/MUSA/pull/132)
  (open against `main`, branch `dev/rm-007-task-056-protocol`).
- M2 ([TASK-057](../tasks/TASK-057-controlled-synthetic-corpus.md)) rendered and
  audited all 375 clips (`375/375` usable, `0` collisions, `eligible_for_scoring: true`)
  in [PR #134](https://github.com/valeesGB/MUSA/pull/134); see
  [corpus audit](../experiments/2026-11-21-rm007-controlled-synthetic-corpus.md).
- M3 ([TASK-058](../tasks/TASK-058-controlled-synthetic-retrieval.md)) ran CLAP,
  MuQ-MuLan Large, and CLaMP 3 SAAS on RTX 4070 (`valerio-ws`), published
  checksummed rankings and `top-k.png`, and verified artifact-only replay in
  [PR #135](https://github.com/valeesGB/MUSA/pull/135); see
  [retrieval evidence](../experiments/2026-11-21-rm007-controlled-synthetic-retrieval.md).
- Follow-up ([TASK-063](../tasks/TASK-063-controlled-synthetic-partial-diagnostics.md),
  [Issue #139](https://github.com/valeesGB/MUSA/issues/139), [PR #140](https://github.com/valeesGB/MUSA/pull/140))
  added artifact-only partial-attribute `Hit@1/5/10` diagnostics and
  `partial-attributes.png` without rerunning inference or altering saved
  rankings.
- Next action: review and merge PRs [#135](https://github.com/valeesGB/MUSA/pull/135)
  and [#140](https://github.com/valeesGB/MUSA/pull/140) (after merged [#132](https://github.com/valeesGB/MUSA/pull/132)
  and [#134](https://github.com/valeesGB/MUSA/pull/134)) to integrate RM-007 into `main`.

## Change history

- 2026-11-21 — Registered RM-007 and TASK-056–TASK-058; completed M1 protocol freeze (TASK-056).
