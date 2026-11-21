# Controlled synthetic benchmark protocol (RM-007)

## State

Frozen v1, 2026-11-21, before rendering or retrieval inference.

## Related records

[Evaluation index](index.md), [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-056](../tasks/TASK-056-controlled-synthetic-protocol.md),
[RM-006 protocol](instrument-effect-protocol-v1.md), and
[RM-005 pilot protocol](single-instrument-protocol-v1.md).

## Purpose and comparison baseline

RM-007 uses the **same canonical English production prompt** to select a
deterministic CPU audio render recipe, derive structured ground-truth labels
from that recipe, and query each audio-text retriever. Unlike RM-006—where each
`(instrument, effect, seed)` clip is generated independently by Stable Audio and
audible effect presence remains unverified—RM-007 synthesizes one deterministic
dry stem per `(profile_id, seed)` and derives all five effect variants directly
from that stem with identical frame counts.

Use RM-005 ([tracker #101](https://github.com/valeesGB/MUSA/issues/101)) as the
single-instrument baseline and compare patterns with RM-006
([tracker #117](https://github.com/valeesGB/MUSA/issues/117)) with their
different catalogs and label sources in view.

> **Scope limit:** This benchmark measures recipe-defined matches. Perceived
> realism remains unmeasured.

## Corpus and dry profiles

Cross **25 frozen dry profiles** with **5 production effects** (`dry`,
`hall_reverb`, `delay`, `low_pass`, `overdrive`) for **125 conditions**:

- **Percussion (9 profiles):** 5 loop profiles (`perc-loop-01`–`05`) varying
  tempo (`96`, `120`, `128`, `144` BPM) and groove (`straight`,
  `four_on_the_floor`, `swung`, `syncopated`, `halftime`); 4 one-shot profiles
  (`perc-shot-01`–`04`) varying voice and pitch register (`low` kick drum,
  `mid` snare drum, `mid_low` tom drum, `high` closed hi-hat).
- **Synth bass (8 profiles):** 4 loop profiles (`bass-loop-01`–`04`) varying
  tempo (`96`, `120`, `128`, `144` BPM), key (`C minor`, `A minor`, `F minor`,
  `D minor`), and groove (`straight`, `syncopated`, `offbeat`, `halftime`); 4
  one-shot profiles (`bass-shot-01`–`04`) varying pitch (`C2`, `E2`, `G2`, `A2`).
- **Synth pluck (8 profiles):** 4 loop profiles (`pluck-loop-01`–`04`) varying
  tempo (`96`, `120`, `128`, `144` BPM), key (`G major`, `C major`, `A minor`,
  `E minor`), and groove (`straight`, `syncopated`, `swung`, `halftime`); 4
  one-shot profiles (`pluck-shot-01`–`04`) varying pitch (`C4`, `E4`, `G4`, `A4`).

All loop tempos divide `2 bars * 4 beats * 60 s * 48,000 Hz = 23,040,000`
evenly, giving exact integer frame counts (`240000`, `192000`, `180000`,
`160000`). All one-shots have exact length `2.5 s` (`120000` frames at `48 kHz`),
with dry note durations leaving at least `1.3 s` of tail headroom inside the
clip for reverb and delay tails.

## Canonical prompts and prompt-to-recipe bijection

Freeze one canonical English production prompt per condition in
`benchmarks/controlled-synthetic-v1/recipes.json` and reuse that exact text in
`benchmarks/controlled-synthetic-v1/queries.json`:

- **Percussion loop:** `Percussion loop at {tempo_bpm} BPM with a {groove_label} groove, {effect_phrase}.`
- **Percussion one-shot:** `{pitch_label} {voice_label} percussion one-shot, {effect_phrase}.`
- **Melodic loop:** `{instrument_label} loop in {key} at {tempo_bpm} BPM with a {groove_label} groove, {effect_phrase}.`
- **Melodic one-shot:** `{instrument_label} one-shot on note {pitch}, {effect_phrase}.`

Effect phrases:

| Effect ID | Canonical prompt phrase |
| --- | --- |
| `dry` | `dry with no added effects` |
| `hall_reverb` | `with long hall reverb` |
| `delay` | `with rhythmic delay echo repeats` |
| `low_pass` | `with a heavy low-pass filter` |
| `overdrive` | `with gritty overdrive distortion` |

All 125 prompts are mutually distinct (case-insensitive) and form a bijection
with the 125 frozen recipes. Retrievers receive only the query text and audio;
recipes, labels, and seeds stay in the evaluation manifest.

## Splits and deterministic CPU synthesis contract

- **Seeds and splits:** development seed `300` (`125` attempts), held-out seeds
  `301` and `302` (`250` attempts), `375` attempts total. Schedule all `125`
  development attempts before the `250` held-out attempts.
- **Audio format:** CPU synthesis using pinned `numpy`, `scipy`, and `soundfile`
  ([synth.lock](../../requirements/rm007/synth.lock)), `48,000 Hz`, mono
  (`channels=1`), 32-bit IEEE `FLOAT` WAV (`subtype="FLOAT"`), internal DSP in
  `float64` cast to `float32` on output.
- **Dry-first stem derivation:** For each `(profile_id, seed)` pair (`75` stems
  total: `25` dev, `50` held out), instantiate an isolated `PCG64` generator
  from `(profile_id, seed)` and render one deterministic dry stem. Derive all
  five effect variants directly from that exact dry array with identical frame
  counts.
- **Seed variation:** Seeds `300`, `301`, and `302` vary non-label performance
  and micro-synthesis details within frozen bounds (melodic note pattern within
  the frozen key, microtiming/velocity humanization within the frozen groove,
  subtle detune/filter/transient variation) so every clip preserves its recipe
  attributes while preventing cross-split duplicates.
- **Frozen effect DSP parameters:** Owned by
  `benchmarks/controlled-synthetic-v1/settings.json`:
  - `dry`: identity pass-through peak-normalized to `-1.0 dBFS`.
  - `hall_reverb`: deterministic synthetic hall IR (`rt60_s=2.8`,
    `pre_delay_ms=25.0`, `damping_hz=4500.0`, `dry_mix=0.65`, `wet_mix=0.55`),
    circular-wrapped for loops and 20 ms fade-out on one-shots, RMS-matched to
    dry under `-1.0 dBFS` ceiling.
  - `delay`: feedback delay (`0.75` beats dotted-8th for loops, `250 ms` for
    one-shots, `feedback=0.48`, `dry_mix=0.85`, `wet_mix=0.50`,
    `feedback_lpf_hz=4000.0`), circular-wrapped for loops and 20 ms fade-out on
    one-shots, RMS-matched to dry.
  - `low_pass`: 4th-order Butterworth SOS filter (`300 Hz` for `synth_bass`,
    `800 Hz` for `percussion` and `synth_pluck`), RMS-matched to dry.
  - `overdrive`: `tanh` soft-clipping (`drive_gain=6.0`, `dc_block_hz=20.0`,
    `tone_lpf_hz=6500.0`), RMS-matched to dry.

## Corpus audit gates (TASK-057)

- Verify development rerender determinism (bit-identical WAV and decoded PCM
  SHA-256 hashes on repeated runs) and effect-specific DSP fixtures before
  rendering held-out stems.
- Reconcile all 375 attempts in a portable recipe ledger recording WAV and
  decoded PCM SHA-256 hashes, frame counts, sample rate, channel count, and
  audit findings. Keep WAVs local (outside Git).
- Block the main retrieval comparison on any:
  - missing or non-usable renders (`pending_attempts` or failures),
  - WAV/PCM hash integrity failures,
  - frame-count mismatches across the five effect variants of any dry stem,
  - cross-split duplicates (identical WAV or PCM hash across development and
    held-out splits), or
  - identical audio (WAV or PCM hash) with conflicting labels.

## Retrievers, scoring, and replay rules (TASK-058)

- **Models:** Reuse the three pinned retrievers from RM-005/RM-006: **CLAP**,
  **MuQ-MuLan Large**, and **CLaMP 3 SAAS** (verified via
  [clap.lock](../../requirements/clap.lock),
  [models.json](../../requirements/rm005/models.json),
  [mulan.lock](../../requirements/rm005/mulan.lock), and
  [clamp3.lock](../../requirements/rm005/clamp3.lock)).
- **Development smoke:** Smoke-test all three models on development audio before
  held-out ranking.
- **Ranking and tie breaking:** Save complete rankings and raw scores over all
  `250` held-out clips for all `125` queries. Sort scores descending, breaking
  exact score ties by `candidate_id` ascending.
- **Reference rankings:**
  - `random`: ascending SHA-256 of UTF-8 `42:{query_id}:{candidate_id}`, then
    `candidate_id`, with effective score `-rank`.
  - `metadata`: exact recipe-attribute match (`1` if every requested attribute
    matches, `0` otherwise), tie-broken by `candidate_id`.
- **Relevance rule:** Binary exact match on every requested attribute of the
  query (`instrument_id`, `form`, `tempo_bpm`, `key`, `pitch`, `groove`,
  `percussion_voice`, `effect_id`). Every query has **exactly 2 held-out
  matches** (`seeds 301, 302`).
- **Metrics and plots:**
  - Lead with **Hit@1/5/10** and **Recall@1/5/10** (a query is a hit at `k` iff
    at least one top-`k` candidate satisfies every requested attribute).
  - Report **Precision@k**, correct-result counts (`hits@k`), and **AP** over
    the complete 250-clip ranking.
  - Plot Hit@k, Precision@k, and Recall@k as `k` increases, with cutoffs `1`,
    `5`, and `10` marked.
  - **Effect-only AP:** Filter the full ranking to the query's matched dry
    profile (`10` held-out candidates: `5 effects * 2 seeds`, `2` positives)
    and compute AP over all 10 candidates.
  - Report per-effect summaries, same-seed win/tie/loss counts (1 / 0.5 / 0
    credit across directed effect pairs and complete 5-condition groups), and
    paired model differences on shared query IDs.
- **Artifact-only replay:** Verify that saved rankings reproduce every reported
  metric, denominator, and plot without rerunning model inference.

## Verification commands

Run from the repository root before rendering:

```sh
shasum -a 256 -c benchmarks/controlled-synthetic-v1/SHA256SUMS
uv run --no-sync python -m scripts.freeze_controlled_synthetic_protocol
```
