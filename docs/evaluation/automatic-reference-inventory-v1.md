# Automatic reference inventory and resource estimates v1

## State

Audited 2026-11-10 for [TASK-040](../tasks/TASK-040-automatic-reference-audit.md).
Proposed controls and resource estimates; no acquisition, rendering, inference,
listening or annotation collection was performed. Role and perceived-timbre
accuracy remain unsupported. The machine-readable inventory and estimates are
registered below and verified by an offline checker.

## Updated

2026-11-10.

## Related records

[TASK-040](../tasks/TASK-040-automatic-reference-audit.md),
[RM-004](../roadmaps/RM-004-automatic-assessment-validation.md),
[issue #88](https://github.com/valeesGB/MUSA/issues/88),
[audit experiment](../experiments/2026-11-10-reference-audit.md),
[machine inventory](../experiments/artifacts/reference-audit-v1/inventory.json),
[resource estimates](../experiments/artifacts/reference-audit-v1/resource-estimates.json),
[verification receipt](../experiments/artifacts/reference-audit-v1/verification.json),
[release verification receipt](../experiments/artifacts/reference-audit-v1/release-verification.json),
[expanded release evidence](../experiments/2026-11-09-expanded-release.md),
[FSLD audit](../experiments/2026-11-05-fsld-catalog-audit.md),
[CLAP settings](../design/clap-candidate-v1.md),
[release design](../design/generated-release-v1.md).

## Question and scope

Which duration, tempo, instrument-identity and CLAP reference fields can be
independently verified before TASK-041 freezes the evaluation protocol? What
sources, controls, sample sizes, renderers, grouping and budgets are feasible
without human listening? This audit is automatic-only. It reuses existing local
evidence and the existing release verifier; it does not acquire data, render
audio, run model inference, collect listener responses or fit thresholds.

## Method and existing evidence

The audit inspected the current duration/BPM implementation
([acoustics.py](../../src/musa/retrieval/acoustics.py)), the pinned CLAP encoder
([clap.py](../../src/musa/retrieval/clap.py)), the generated-analysis and
coherence paths, and the existing RM-003 release evidence. It verified the local
release with its existing verifier:

```sh
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.release_generated verify data/releases/generated-192-v1
```

The verifier reported `verified: true`, 192 usable attempts, 4,258 checksummed
files and 692,252,059 bytes, with inference-free replay. The
`checksums.json` SHA-256 was
`6b3ae1b2d334f39aca89f25e5fe9c878f3de88efcc555f8810ed86ffdef587ec` before and
after verification; no release bytes changed. The measured replay took 37.439 s
on this workstation. This establishes package integrity and saved-evidence
replay, not musical accuracy.

The inventory was then checked offline. The default invocation is read-only;
it writes neither a receipt nor checksums:

```sh
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.verify_reference_inventory
```

The canonical full receipt is written only with explicit output paths:

```sh
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.verify_reference_inventory \
  --full-release \
  --receipt docs/experiments/artifacts/reference-audit-v1/verification.json \
  --checksums docs/experiments/artifacts/reference-audit-v1/checksums.json
```

The receipt binds the inventory, estimates, release checksums and all 4,258
release files, and its `command` field records the actual `--full-release` mode.
No audio was rendered or inferred.

## Independently verifiable fields

| Field | Machine-verifiable | Independent truth | Truth scope | Claim status | Concrete limitation |
| --- | --- | --- | --- | --- | --- |
| File integrity, decode, finite PCM | yes | yes | physical/construction | supported | Integrity is not musical correctness. |
| Duration (decoded frames / rate) | yes | yes | physical/construction | supported | A physical property, not quality. |
| Sample rate and channels | yes | yes | physical/construction | supported | Format compliance is not quality. |
| Onset times of constructed controls | yes | yes | physical/construction | constructed controls only | Generated audio has no independent onset truth. |
| Tempo of constructed controls | yes | yes | physical/construction | constructed controls only | Half/double ambiguity must remain visible. |
| Annotated source tempo (FSLD) | yes | yes | documented metadata | reference-domain with limits | 1,816/9,486 full rows eligible; annotations are not perceptual truth. |
| Requested generation tempo | yes | yes | documented metadata | intent only | Requested BPM is never accuracy truth. |
| Instrument identity (MIDI/source metadata) | yes | yes | documented metadata | metadata identity only | A program/label does not prove acoustic timbre or role. |
| Musical role (bass/drums/keys/lead) | no | no | perceptual | unsupported without listening or independent annotation | CLAP scores are relative similarities, not role truth. |
| Perceived timbre | no | no | perceptual | unsupported without listening | Instrument identity is not timbre. |
| Key | no | no | perceptual | not requested | Do not add an invented key requirement. |
| Technical usability | yes | yes | physical/construction | supported | Technical checks are not musical quality. |
| Loop continuity (technical) | yes | yes | physical/construction | application diagnostic only | A boundary metric is not perceptual loop quality. |
| Loop continuity (perceptual) | no | no | perceptual | unsupported without listening | No listening in scope. |
| No vocals / isolated part | no | no | perceptual | unsupported without listening or a validated detector | Prompts and source metadata are not proof. |
| Mixture composition | yes | yes | physical/construction | constructed mixtures only | Known gains do not establish audibility. |
| Perceptual mixture audibility | no | no | perceptual | unsupported without listening | No listening in scope. |
| Generated-domain musical accuracy | no | no | perceptual | unsupported without independent generated-domain labels | Reference-domain accuracy and model agreement are not substitutes. |

The full field table, including verification methods and limitations, is in
`inventory.json` under `field_verifiability`.

## Source dispositions

All proposed sources have an access, license and provenance disposition. No
unavailable source is treated as acquired.

| Source | Access | License/provenance disposition | Use |
| --- | --- | --- | --- |
| 192-clip local release | available local | Stable Audio Community License + Gemma Terms; local research only, no public redistribution | evaluated material only; prompt labels are intent |
| Original/expansion source bundles | available local | same generator terms; ignored local provenance | provenance only |
| FSLD full (9,486 loops) | available local | CC0/CC-BY per file; per-file verification required | reference-domain annotations with limits |
| FSLD proxy (400 loops) | available local | same FSLD terms | reference-domain annotations; used in RM-001, not held out |
| OpenMIC-2018 | available local | 82 per-track CC license titles; 318 CC0/public-domain rows; no blanket redistribution | instrument identity only; no tempo/role |
| IRMAS TestingData Part 1 | available local | CC BY-NC-SA 3.0; non-commercial, no redistribution/modification | instrument identity only; no bass/percussion |
| MedleyDB metadata v3 | metadata local | metadata repository MIT; audio CC BY-NC-SA 4.0 and restricted | metadata only; no local tempo field or audio |
| MedleyDB sample archive | partial local | CC BY-NC-SA 4.0; two tracks | screened out as too small/incomplete |
| LAION-CLAP checkpoint | available local | CC0-1.0 model card and package license | assessor, not ground truth; pretrained on AudioSet/LAION |
| Stable Audio checkpoint | available local | Stable Audio Community License + Gemma Terms | generator provenance only |
| Librosa 0.11.0 | available local | ISC | implementation reference |
| FluidSynth | not installed | LGPL-2.1-or-later | renderer candidate; requires decision |
| SoundFont asset | not acquired | not selected/unverified | renderer asset candidate; requires license review |
| MusicCaps | not acquired | CC BY-SA 4.0 captions; AudioSet/YouTube audio | rejected: contamination and non-local audio |
| Song Describer Dataset | not acquired | CC BY-SA 4.0; per-track licenses | eligible pending approval; not acquired |
| Groove MIDI Dataset | not acquired | CC BY 4.0 | eligible pending approval; drum-only |
| NSynth | not acquired | CC BY 4.0 | eligible pending approval; instrument identity only |

The full records, including local hashes, counts, uncertainty and contamination
risk, are in `inventory.json` under `sources`.

## Controls, renderers and identity versus function

Proposed deterministic controls:

- 120 timing signals: 6 tempos × 4 durations × 2 sample rates × 2 click
  patterns, plus 24 edge cases (silence, sustained tones, noise, DC, clipping,
  tempo ramp, swing and half/double ambiguity).
- 96 MIDI note-event controls: 4 roles × 2 programs × 3 tempos × 2 durations ×
  2 articulations, rendered by a project-owned additive synthesizer (no external
  asset) or, optionally, FluidSynth plus a licensed SoundFont.
- 24 known-gain two-stem mixture controls.
- The existing 192-clip release is reused as evaluated material; it is not
  reference truth.

A MIDI program or source instrument label establishes a documented identity
(program, channel, notes, pitch, velocity, tempo map, duration). It does not
establish an acoustic timbre, a perceived musical role, mixture audibility,
isolation, no-vocals or loop quality. No construction metadata or source label
can replace independent listening or perceptual annotation for those fields.

## Resource estimates

All numbers are estimates unless marked measured; no audio was rendered.

| Set | Clips | Audio (s) | New storage | Runtime estimate | Acquisition |
| --- | ---: | ---: | ---: | ---: | --- |
| Timing controls | 120 | 1,128 | 217.6 MB | ~3.5 min CPU | none |
| MIDI additive controls | 96 | 720 | 139.4 MB | ~2.5 min CPU | none |
| MIDI FluidSynth controls (optional) | 96 | 720 | 169.4 MB | ~4.5 min CPU | FluidSynth + SoundFont |
| Mixture controls | 24 | 240 | 47.1 MB | ~1.1 min CPU | none |
| Existing release | 192 | 1,920 | 0 new (692.3 MB existing) | 37.439 s measured replay + ~5 min CLAP estimate | none |
| Reference-domain metadata joins | 0 | 0 | 0 new | ~1 min CPU | none |
| Reports | — | — | 10.5 MB | ~5 min CPU | none |

Totals: 240 new control clips and 432 evaluated clips including the existing
release; 414.6 MB new storage without FluidSynth (444.6 MB with it); 822 s
estimated CPU without FluidSynth (942 s with it). Proposed budget: 600 MB new
storage, 1,800 s CPU, no GPU, no new acquisition. The optional external sources
are not acquired and would require separate approval.

Held-out grouping is by source recording/track and construction family, never by
individual clip. FSLD duplicate-byte groups and proxy/full overlaps stay together;
OpenMIC groups by album/track; IRMAS excerpts from the same recording stay
together; synthetic controls stay with their tempo/pattern family and seed; the
release keeps its 96 matched A/B pairs and 48 four-seed groups together. No model
fitting is planned; if tuning is introduced, it must use a frozen development
split and leave confirmation groups untouched. Contamination controls disclose
CLAP pretraining/shared representation, prompt labels as intent, prior inspection
of generated outcomes and the separation of reference-domain from
generated-domain claims.

Instrument coverage: 4 requested roles, 8 requested timbres, 8 MIDI programs, 8
additive harmonic templates, 20 OpenMIC instrument classes, 11 IRMAS classes and
1,006 NSynth instruments (not acquired). None of these establishes perceived
role or timbre.

## Decisions needed for protocol freeze

TASK-041 must decide: eligible fields; control/renderer choice; whether any
external source is acquired; sample sizes and held-out grouping; metrics,
tolerances and uncertainty; runtime/storage budget; contamination/independence
statement; reporting of unsupported fields; access/license approvals; and
environment pins. The ten decisions, options and defaults are enumerated in
`inventory.json` under `decisions_needed`.

## Unsupported fields and limitations

- Role, perceived timbre, key, perceptual loop quality, no-vocals, isolation,
  perceptual mixture audibility and generated-domain musical accuracy remain
  unsupported without listening or independent perceptual annotation.
- FSLD provides reference-domain annotations only: 1,816/9,486 full rows have
  eligible BPM and 1,105/9,486 have eligible role; it is not a held-out
  generated-domain reference and was used in retrieval development.
- CLAP was pretrained on AudioSet/LAION and shares its representation with
  retrieval; model agreement is not independent evidence. MusicCaps is rejected
  for contamination.
- The 192 generated outcomes were already inspected; prompt labels are intent,
  not truth. No independent generated-domain labels exist.
- Release verification establishes integrity and saved-evidence replay, not
  musical accuracy or upstream licensing beyond the recorded dispositions.
- No acquisition, rendering, inference, listening or annotation collection was
  performed by this audit.
- Every published limitation distinguishes physical/construction or documented
  metadata truth from perceptual claims. Physical/construction facts include file
  integrity, decoded duration, constructed tempo, MIDI program identity and
  technical usability; role, perceived timbre, key, isolation, no-vocals,
  perceptual loop quality, perceptual mixture audibility and generated-domain
  musical accuracy remain perceptual claims that this audit does not establish.

## Reproduction

```sh
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.release_generated verify data/releases/generated-192-v1
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.verify_reference_inventory
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.verify_reference_inventory \
  --full-release \
  --receipt docs/experiments/artifacts/reference-audit-v1/verification.json \
  --checksums docs/experiments/artifacts/reference-audit-v1/checksums.json
UV_CACHE_DIR=.uv-cache uv run --no-sync pytest tests/test_reference_inventory.py -q
```

With explicit output paths, the verifier writes `verification.json` and
`checksums.json` in the artifact directory; the default invocation is read-only.
Large audio remains outside Git.

## Review state

[PR #95](https://github.com/valeesGB/MUSA/pull/95) is open for review against
`dev/rm-004-automatic-evaluation`; issue #88 remains open. The task, registry,
roadmap and project status record the audit evidence and review state.
