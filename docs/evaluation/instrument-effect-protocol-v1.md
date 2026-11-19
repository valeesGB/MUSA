# Instrument and production effect retrieval protocol

## State

Frozen v1, 2026-11-19, before generation.

## Related records

[Evaluation index](index.md), [RM-006](../roadmaps/RM-006-instrument-effect-retrieval.md),
[TASK-053](../tasks/TASK-053-instrument-effect-protocol.md), and
[RM-005 pilot protocol](single-instrument-protocol-v1.md).

## Generation and query design

Use piano, acoustic drum kit, electric bass and acoustic guitar. Append one
space and the exact suffix below to `An audio sample featuring a single instrument: {instrument}.`.
Cross all four instruments with all five conditions so the scheduled effect
labels are balanced within each instrument. Report any imbalance from failures.

| Effect ID | Generation prompt suffix | Example query |
| --- | --- | --- |
| dry | Use a dry recording with no added effects. | Dry acoustic guitar I can process myself |
| hall_reverb | Add hall reverb with a long decay. | Piano with a long, spacious tail |
| delay | Add delay with clearly audible echo repeats. | Acoustic guitar with repeats trailing each phrase |
| low_pass | Apply a low-pass filter that clearly cuts the high frequencies. | Acoustic drums with the top end rolled off |
| overdrive | Apply audible overdrive distortion. | Electric bass with a gritty driven tone |

Use Stable Audio 3 Medium with the pinned RM-005 settings (ten seconds,
eight steps, batch size one, inherited decoding settings and FLOAT WAV).
Schedule seeds 200–207 for development and 208–239 for held-out evaluation
in each cell. This gives 160 development and 640 held-out attempts, 800 total.
Matching seeds align generation settings across conditions. Every cell contains
separately generated performances, so matched comparisons cannot isolate a
signal-processing effect on a fixed performance.

Freeze 60 English target queries (three per instrument/effect label, including
two natural paraphrases) and four instrument-only queries (one per instrument)
before generation. The table gives illustrative search wording. The manifest owns the literal queries. Store stable query IDs,
literal text and targets in the evaluation manifest. The model adapters receive
only query text and decoded audio (or WAV bytes as required by the adapter).
Join prompt labels, seeds, identity and hashes outside the encoders.

## Vocabulary rationale

- Splice's sample-pack listing includes dry and reverb tags and uses overdrive
  in its pack title. [Splice, Power Tools Presents – Overdrive I](https://splice.com/sounds/packs/splice/power-tools-presents-overdrive-i/samples?column_sort=bpm&order=DESC&page=7).
- The Altiverb impulse-response library provides examples of sampled halls and
  dry material played through delay. [Audio Ease, Altiverb IR library](https://www.audioease.com/altiverb/browse.php).
- Loopcloud's sample-browser manual documents low-pass filtering as a
  processing option. [Loopcloud user manual](https://www.loopmasters.com/lc/resources/LoopcloudUserGuide.pdf).

These are examples of vocabulary used in sample discovery and processing.
All benchmark labels record requested instrument and effect. Audible effect
presence remains unverified.

## Audit and ranking

Key attempts by instrument ID, effect ID and seed. Record exact prompt, split,
settings identity, terminal state and WAV and decoded PCM hashes and format when
available. Reconcile every scheduled attempt and report usable counts over
scheduled counts per instrument/effect cell and split. Retain all usable clips
locally. Publish the portable ledger and collision inventory. Block aggregate
scoring for cross-split duplicates, identical audio with conflicting labels,
hash verification failures, or zero held-out positives for any label.

Run CLAP, MuQ-MuLan Large and CLaMP 3 SAAS on the same usable held-out catalog
after development smoke checks. Reuse RM-005's [CLAP pin](../design/clap-candidate-v1.md)
and [alternative model manifest](../../requirements/rm005/models.json) and
environment locks. Save full rankings and raw scores with stable candidate-ID
tie breaking. Include seeded random ranking and exact label lookup. For lookup,
rank matching labels first, breaking ties by candidate ID. For instrument-only
controls, lookup matches instrument across all effects.

## Metrics and verification

- Primary metric is within-instrument average precision (AP). Filter the full
  ranking to the queried instrument using manifest labels and score the target
  effect. AP sums precision at every relevant rank and divides by all usable
  positives in the corresponding catalog.
- Also report full-catalog AP and precision@5 for joint instrument/effect
  relevance. Precision@5 divides matching clips by five. Report per-query,
  per-effect and per-instrument results. Average queries within each label
  before macro averaging labels. Report phrasing spread across each label's
  three queries and model differences paired on identical query IDs.
- For each query, compare its target clip against each of the four other
  conditions at the same instrument and seed. Count score wins as 1, ties as
  0.5 and losses as 0. Report each directed target-effect versus competing-effect
  cell with the complete-pair count and missing-pair count. Also report results
  on complete five-condition groups. Compare the target score with the
  maximum competing score and use the same win, tie and loss credits. A
  missing clip excludes its pair and excludes the seed from the complete
  five-condition group metric.
- Report instrument-only full-catalog AP and precision@5 alongside effect
  results. Relevance for these controls is instrument membership across effects.
- Verify calculations on hand-ranked fixtures, including ties, missing pairs
  and scoring gates. Save exact commands, versions, checksums, rankings and
  denominators. Replay the report from saved artifacts without inference.
  Completion requires verified evidence and has no minimum model score.

## Resource limits and stop rules

- Use one visible RTX A6000, offline, with local pinned assets. Execute the 160
  development requests before the 640 held-out requests. Cap generation at 800
  attempted requests, 7,200 seconds of cumulative runner time after preflight
  and 8 GiB in the local corpus bundle. The runner reserves 32 MiB before each
  dispatch. Stop dispatch at the first exhausted limit. Let the current attempt
  finish and record unstarted requests as resource exhausted. Record interrupted
  in-flight work as terminal uncertainty on resume. Keep all failures and use no
  retries or replacement seeds.
- Use up to 7,200 seconds per model process, including load and development
  smoke. Check one first usable development clip per instrument/effect cell
  against all 64 frozen queries before ranking. Stop that model if the smoke
  cannot cover all 20 cells or returns invalid scores. Publish no aggregate
  comparison unless all three model outputs and both references validate.
- Fleet availability and generation limits were chosen from the observed
  RM-005 throughput and the local offline assets. The budget reserves capacity
  for eight hundred ten-second stereo FLOAT WAVs and the ledger.

## Exact scoring and report rules

- Sort learned scores descending, then candidate ID ascending. Random uses
  ascending SHA-256 of UTF-8 `42:{query_id}:{candidate_id}`, then candidate ID.
  For same-seed comparisons its effective score is the negative rank, so its
  comparison order agrees with its ranking. Metadata scores are 1 for matches
  and 0 for other candidates.
- Report query, label, instrument, effect and overall means. Take the arithmetic
  mean across the three phrasings before averaging labels. Phrasing spread is
  max minus min across a label's queries, retaining min and max. Report paired
  differences in both AP measures and precision@5 on shared query IDs for each
  pair of models, with the same grouping as absolute scores.
- Sum win, tie and loss counts by directed effect pair over all instrument,
  query and seed comparisons. Divide wins plus half the ties by complete pairs.
  Report the corresponding missing count and report the same credit across
  complete five-condition groups, grouped by target effect. Undefined ratios
  are null. A within-split duplicate with identical labels remains a distinct
  attempt, with the collision listed in the audit.
- Use `sha256sum -c benchmarks/instrument-effect-v1/SHA256SUMS` and
  `uv run --no-sync python -m scripts.freeze_instrument_effect_protocol`
  from the repository root before generation.
