# Automatic evaluation protocol v1

Frozen 2026-11-18 for [TASK-041](../tasks/TASK-041-automatic-evaluation-protocol.md)
and [RM-004](../roadmaps/RM-004-automatic-assessment-validation.md). Verify this
document and its fixed inputs from the repository root:

```sh
sha256sum -c benchmarks/generated-v1/automatic-evaluation-v1.sha256
uv run --no-sync python -m scripts.verify_reference_inventory
```

The second command checks the [source audit](automatic-reference-inventory-v1.md).
Before each downstream run, verify the protocol and the
[original release](../design/generated-release-v1.md) using
`uv run --no-sync python -m scripts.release_generated verify data/releases/generated-192-v1`.
Require release checksums.json SHA-256
`6b3ae1b2d334f39aca89f25e5fe9c878f3de88efcc555f8810ed86ffdef587ec`.
The 192 outcomes have already been inspected and are descriptive. They supply
no independent musical truth. Preserve audio, labels, histories, abstentions and
null receipts. No human listening, annotation, training or audio redistribution.

## Sources, split and resources

Use project-owned procedural PCM and the existing release only. Exclude FSLD
(previously used and annotation-limited), OpenMIC and IRMAS (instrument metadata
with domain and contamination limits), and the remaining external sources and
renderers (see the audit). Acquire zero bytes, use zero GPU hours, and cap new
storage at 600 MB and combined CPU time at 1,800 seconds, including retries and
verification. Allocate 500 s to timing, 900 s to CLAP, 300 s to technical checks
and 100 s to reporting. Run offline with one CPU thread for inference and fixed
BLAS/OpenMP thread counts of one. On a missing pin or exhausted cap, stop that
stage and report planned but unprocessed rows with a reason. No substitute model.

Use Python 3.12 and the checksummed `requirements/clap.lock`. Acoustics uses
`musa.retrieval.acoustics.configuration()` and its unchanged implementation
(22,050 Hz, Librosa 0.11.0, soxr_hq, 512 hop, 120 BPM start, 320 BPM bound).
For CLAP use `musa.retrieval.clap.settings()` and the exact CPU configuration
in `timbre-scoring-v1.json`, including checkpoint SHA, source and tokenizer
revisions, seed 42, float32, deterministic algorithms and batch one. Disclose
AudioSet/LAION pretraining and the shared retrieval encoder. Record actual
dependency versions, native library versions, CPU, commands, elapsed and CPU
time, asset digests, code revision and dirty state.

Allocate by composition and renderer family before making waveforms. Timing
family A and instrument bank A are development. Timing family B and bank B are
held out, with separate event patterns and rendering envelopes. Each edge
fixture inherits its family, and each mixture uses stems from one bank. All
derived rates, durations, gains, stereo variants and transformations inherit the
source group and split. Group timing by family and nominal tempo, instruments
by bank and template code, mixtures by unordered stem-template pair, and edge
fixtures by family and case type. Verify that no source composition ID, renderer
family or audio digest crosses splits before scoring. Develop on A, freeze
runner code and commands, then score B once. No primary setting is tuned on B.
These fixed families measure the chosen procedural domains.

## Procedural controls

For all controls write little-endian signed PCM16 WAV. Compute in float64 and
quantize round-to-nearest ties-to-even after scaling by 32768, saturating to
[-32768, 32767]. Frame count is exact duration times sample rate, with event
offsets rounded to nearest frames, ties-to-even. Sum overlapping events and
truncate at the file boundary. Times are seconds, frequencies Hz. Pulses and
notes begin at phase zero. Use NumPy PCG64 with seeds 4101 (A) and 4102 (B)
for the noise fixtures, a fresh generator for each fixture.

- **96 timing files.** Cross both families, BPM 73, 80, 97, 110, 127, 140,
  durations 4, 6, 8, 10 s and rates 22,050 and 48,000 Hz. Mono. One pulse per
  beat starting at 0.1 s. Family A uses 4/4 and a 1 kHz sine pulse with
  envelope `exp(-t/0.004)` truncated at 20 ms. Family B uses 3/4 and a 700 Hz
  sine with a 30 ms triangular envelope peaking at 5 ms, plus an offbeat at
  2/3 of each beat with one quarter of that beat's amplitude. Downbeat amplitude
  0.65, all other beats 0.4. Store nominal beat times separately from subdivisions.
- **24 edge files.** Each family has the following twelve 8 s fixtures at
  22,050 Hz. Base is its 110 BPM pattern unless described otherwise.
  Silence (all zero), quiet (base × 1/1024), sustained (220 Hz sine at 0.25),
  noise (uniform [-0.1,0.1]), DC (+0.125 constant), clipping (base × 8,
  saturating), cancellation (stereo base and its negation), ramp (pulse period
  after beat index i is `60/(80+5*i)`), swing (base with an offbeat at 2/3
  replacing any original subdivision, at 0.5× beat amplitude), sparse (even
  beat indices only), ambiguous (even beat indices × 1 and odd × 0.5, no
  subdivisions), and boundary step (constant +0.125 for the first 4 s and
  -0.125 for the remainder). Only the base grid of quiet, clipping and
  swing has a single nominal BPM target here. Sparse, ambiguous and ramp use
  construction schedules and available estimates, with no single accuracy target.
  Cancellation preserves channel events and has zero mono input.
- **96 additive instrument proxies.** Each bank has eight template codes in the
  order electric bass, synthesized bass, acoustic drum kit, electronic drum
  kit, piano, synthesizer pad, electric guitar and monophonic synthesizer.
  These names identify design intent. Cross 80/110/140 BPM and 6/10 s at
  48 kHz mono. Use repeated four-beat bars starting at 0.1 s. Bank A plays on
  beats 0, 1, 2, 3 with root MIDI pitches 48, 53, 55, 50; bank B plays at
  beats 0, 0.75, 2.5 with roots 51, 46, 56. MIDI pitch p has frequency
  `440 * 2**((p-69)/12)`. Bass plays roots minus 12, drums use frequencies
  65, 180, 300, 180 cyclically per event, keys play root plus intervals
  0/4/7, lead plays root plus 12. The eight harmonic weight triples per
  template are (1,.45,.18), (1,.12,.65), (1,.62,.21), (1,.23,.72),
  (1,.53,.31), (1,.31,.11), (1,.71,.39), (1,.25,.55). Sum sine harmonics
  1/2/3 weighted by these triples, divide by their weight sum and average
  chord pitches. Multiply by 0.3. For A use a linear attack of 5 ms and
  linear release over the rest of the note. For B use a raised cosine
  `(1-cos(pi*t/attack))/2` attack of 15 ms and squared linear decay.
  Note length is half a beat for A and three quarters of a beat for B,
  except percussion at 90 ms for A and 130 ms for B. Record template code,
  notes, function in the recipe and family. No General MIDI patches or
  external sound assets are used.
- **24 mixtures.** In each bank pair every unordered combination of the four
  roles (bass, drums, keys, lead) using each role's first template at 110 BPM,
  10 s. Add stems with gains (0.5, 0.5) and (0.75, 0.25) in that role order
  using decoded PCM and requantize. Record both hashes and gains.
- **Paired variants.** For each instrument proxy evaluate original, gain × 0.5,
  and reversal of sample order as separate CLAP robustness conditions. For
  regular timing files evaluate original and gain × 0.5. Each variant derives
  directly from decoded original PCM and uses the original rate. Materialize
  variants one at a time in scratch storage. Report their own hashes.
  A sample reversal probes sensitivity to ordering, with no claim that
  perceived semantics were preserved.

## Field definitions and metrics

**Duration and format.** Independently derive reference frames/rate/channels
from the construction manifest. For generated material independently read
little-endian RIFF WAVE `fmt ` and `data` chunks (skip unknown chunks with
word padding). Accept PCM16 and IEEE float32, including the equivalent
extensible subformats, require one format and one data chunk, validate block
align and byte rate, and derive frames by exact division of the data byte
count by block align. Require complete chunks and confirm frames/rate/channels
against the existing decoder before calling duration evidence available. Report signed and absolute
seconds error and exact format agreement. Duration match means absolute error
at most one source frame. Generated request deviation is a separate comparison.

**Tempo.** Use the unchanged point estimate. On nominal-grid cases report signed
BPM error, MAE, median absolute error and hit rate within 4% of reference,
inclusive. Report direct, half and double targets individually, and the union
of those hit windows. Count an octave-related hit only when direct misses
and half or double hits. Never replace the reported estimate. Estimate coverage
uses all eligible rows; report hit counts over both all eligible and available.
For fixtures without a single reference report finite positive response rate,
estimates and failure reasons. For regular timing files additionally compare
paired gain-shift estimates. Test the prior on all timing fixtures using
start BPM 80 and 140 with all other settings fixed, as a separate diagnostic
against the unchanged 120 baseline. Reuse saved generated estimates and
half/direct/double request deviations as descriptive observations.

**CLAP role and timbre.** Reuse the saved four-role and within-requested-role
two-timbre comparisons on the release. For controls use the original four
role strings from `musa.screening.roles.DESCRIPTIONS` in role order and the eight existing timbre
strings from `timbre-scoring-v1.json`. Score within-role pairs and the full
eight. Also score separate expanded sets adding role distractors
`A sung vocal loop.`, `A field recording.` and timbre distractors
`An audio loop played on bowed violin.`, `An audio loop played on trumpet.`.
A universal timbre-only paraphrase is `A repeating passage played on {timbre}.`
using the exact JSON key. Use the same string for every timbre regardless of
role. Role paraphrases in order are `A repeating bass part.`,
`A repeating percussion part.`, `A repeating keyboard part.`,
`A repeating lead melody.`. Run each text set on each audio variant. Score
silence, sustained and cancellation controls with original audio only as
unsupported-input probes. Score mixtures with original audio only and
report both stem-associated ranks without assigning one correct class.
Use float64 dot products of normalized embeddings. Competition rank equals one
plus the number of strictly greater scores. Retain all exact ties, score vectors,
target-minus-best-competitor margin and top-set changes across paired conditions.
Tabulate construction tags versus winning label sets (ties get their own bin)
and report median rank, top-set membership and unique top-1 frequency only as
construction-tag diagnostics. Report availability and changes in rank and
margin on complete pairs, with paired coverage. The artificial templates
cannot establish perceived roles or timbres. No new release CLAP inference.

**Technical usability and boundary diagnostics.** Report invalid/missing decode,
rate, channels, frames and finite PCM. With normalized float64 channels, report
per-channel RMS, absolute DC mean and endpoint saturation fraction (PCM16
codes -32768 and 32767). For IEEE float input report full-scale
excursion fraction (absolute magnitude at least 1), with the integer endpoint
fraction unavailable. Neither flag establishes the cause of a waveform peak.
Report all-zero and nonzero quiet (maximum channel
RMS at most -60 dBFS), saturation (any endpoint code, or any full-scale excursion for float), and potential channel
cancellation (stereo with nonzero energy and mono RMS no greater than 1% of the
larger channel RMS). Retain diagnostics as individual flags. Compare with the
known silence, quiet, DC, clipping, cancellation and clean base constructions,
including sustained and noise confounds. For boundary continuity report maximum
channel absolute first-minus-last difference and compare to that channel's
95th percentile of adjacent absolute sample differences. Report raw values
and flag if the jump strictly exceeds that percentile. Compare the boundary
step to sustained and clean rhythmic controls. If an eligible tempo estimate
exists, report distance from decoded length to the nearest integer number of
estimated beat periods, in beat units. Technical proxies establish neither
audibility of artifacts nor perceptual loop quality.

**Unsupported fields.** No vocals and isolated part have no validated detector
or independent release truth in scope. Constructed stem counts establish a
recipe, with no inference about perceived isolation, audibility or presence
of vocals on generated samples. Perceived role, perceived timbre, perceptual
mixture audibility, musical usability, perceptual loop quality and generated
musical accuracy remain unsupported. Key is `not_requested`. CLAP scores,
detector agreement and prompt values cannot reverse these dispositions.

## Reporting contract and uncertainty

Use versioned JSON/JSONL sidecars outside the release. Write a run manifest
(`musa-automatic-evaluation-run-1`) with protocol digest, inputs/digests, source
licenses, pins, commands, revision, seeds, bounds and resource usage. Emit:

| Artifact | Required row fields |
| --- | --- |
| `controls.jsonl` | Control ID, path, digest, source composition/group, renderer family, split, recipe parameters and seed, parent/stem hashes and gains, exact format, event schedule and per-field eligible reference values/basis |
| `observations.jsonl` | Run ID, control/attempt ID, original and observed audio hash, split/group, field, method/configuration hash, variant and text-set ID, reference basis and value, state/reason, observations including competing scores, and metrics |
| `summary.json` | Field, scope and stratum, planned/eligible/available denominators, unavailable/conflicting reasons, metrics with units and interval metadata, and disposition with rationale |
| `checksums.sha256` | SHA-256 of all deliverable sidecars and manifests |

Use null for absent values with explicit states `unavailable`, `conflicting`,
`unsupported` or `not_requested`. A compatible observation is `available`.
Retain every scheduled identity even after failure. Control and observation
keys must be unique (observation key includes field, method and condition).
Join by ID and audio SHA-256. Use UTF-8 JSON with sorted keys, no NaN, and
row order by key. Report split separately and keep original stability pairs
together. On the generated release report descriptive coverage and metrics
overall and by role, timbre, requested BPM, original/expansion, template and
seed, preserving all 96 A/B pairs and the four-seed groups. Use complete pairs
for paired differences and report missing pairs.

Report per-stratum sample and group counts, with percentile 95% intervals
from 2,000 whole-group bootstrap draws using PCG64 seed 4110, group keys
sorted lexically, sampling the original number of groups with replacement.
Recompute pooled statistics from all rows in sampled groups including
multiplicity. For paired contrasts resample groups with pairs intact. Use
linear quantiles at .025/.975. Suppress intervals below five independent
groups or with undefined replicates and give the reason. Generated summaries
are fixed-cohort descriptors with no population intervals. Control intervals
describe variability within the sampled families and do not account for
between-renderer or external-domain variation.

Acceptance uses source and join verification, documented commands, expected
coverage reconciliation and replay of report metrics from saved observations.
Use `supported` for reproducible measurements against known references in their
defined domain, `limited` for descriptive or robustness evidence, `inconclusive`
for missing inputs or insufficient evidence, and `unsupported` where no valid
reference or diagnostic is in scope. Record threshold hit rates as measured
even when poor. No favorable score is required for release.
