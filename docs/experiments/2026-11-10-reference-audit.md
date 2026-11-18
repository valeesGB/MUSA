# Automatic reference audit and release verification

## State

Recorded observations for [TASK-040](../tasks/TASK-040-automatic-reference-audit.md).
The audit is automatic-only: no acquisition, rendering, inference, listening or
annotation collection. Role/timbre accuracy remains unsupported. The registered
inventory and estimates live in the linked artifacts.

## Updated

2026-11-10.

## Related records

[TASK-040](../tasks/TASK-040-automatic-reference-audit.md),
[RM-004](../roadmaps/RM-004-automatic-assessment-validation.md),
[issue #88](https://github.com/valeesGB/MUSA/issues/88),
[reference inventory](../evaluation/automatic-reference-inventory-v1.md),
[machine inventory](artifacts/reference-audit-v1/inventory.json),
[resource estimates](artifacts/reference-audit-v1/resource-estimates.json),
[release verification](artifacts/reference-audit-v1/release-verification.json),
[inventory verification](artifacts/reference-audit-v1/verification.json),
[expanded release](2026-11-09-expanded-release.md),
[FSLD audit](2026-11-05-fsld-catalog-audit.md).

## Question and reproducibility context

Which reference fields and resources can be verified automatically before
TASK-041 freezes the protocol? The audit started from
`origin/dev/rm-004-automatic-evaluation` after planning PR #94 merged. It reuses
the existing local release `data/releases/generated-192-v1`, existing FSLD,
OpenMIC, IRMAS and MedleyDB local assets, the pinned CLAP checkpoint and the
existing analysis environment. No dataset was downloaded, no audio was rendered,
no model inference was run and no listener data was collected.

Environment: Python 3.12.14, librosa 0.11.0, numpy 1.26.4, soundfile 0.13.1,
scipy 1.15.2, soxr 1.1.0, numba 0.61.2. The pinned CLAP checkpoint SHA-256 is
`fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd`.

## Commands

From the repository root:

```sh
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.release_generated verify data/releases/generated-192-v1
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.verify_reference_inventory
UV_CACHE_DIR=.uv-cache uv run --no-sync python -m scripts.verify_reference_inventory \
  --full-release \
  --receipt docs/experiments/artifacts/reference-audit-v1/verification.json \
  --checksums docs/experiments/artifacts/reference-audit-v1/checksums.json
UV_CACHE_DIR=.uv-cache uv run --no-sync pytest tests/test_reference_inventory.py -q
UV_CACHE_DIR=.uv-cache uv run --no-sync pytest -q
git diff --check
```

The first command replays the release from saved evidence without inference. The
second is the read-only inventory check; it writes nothing. The third rehashes all
4,258 release files and writes the canonical full receipt and checksums only
because explicit output paths are supplied. The receipt `command` field records
the actual `--full-release` mode. The full suite is run after the documentation
updates.

## Outputs and observations

- Existing release verification passed: `verified: true`, 192 usable attempts,
  4,258 checksummed files, 692,252,059 checksummed bytes, inference-free replay.
  The `checksums.json` SHA-256 was
  `6b3ae1b2d334f39aca89f25e5fe9c878f3de88efcc555f8810ed86ffdef587ec` before and
  after; no release bytes changed. Measured replay time: 37.439 s.
- The release tree contains 4,259 files and 692,968,825 bytes including
  `checksums.json`; 192 WAV files total 677,392,896 bytes. The report and prompt
  labels are bound by SHA-256 in the receipt.
- The inventory verifier passed with `full_release_verified: true`: 17 sources,
  7 controls, 21 verifiable fields, 10 protocol-freeze decisions and 12 local
  evidence records. It rehashed all release files and checked the 3 acceptance
  criteria. The default invocation is read-only; the canonical receipt is written
  only with explicit `--receipt`/`--checksums` paths, and its `command` field
  records the actual mode.
- The inventory records 240 proposed new control clips (120 timing, 96 MIDI,
  24 mixture) plus the existing 192 evaluated clips. Estimated new storage is
  414,623,488 bytes without FluidSynth and 444,623,488 bytes with it; the
  proposed budget is 600,000,000 bytes. Estimated CPU runtime is 822.439 s
  without FluidSynth and 942.439 s with it; the proposed budget is 1,800 s. No
  GPU is required.
- Every source has an access/license/provenance disposition. Unavailable
  sources are marked not acquired or rejected; none is treated as acquired.
  FluidSynth and a SoundFont remain uninstalled/unselected. MusicCaps is rejected
  for AudioSet contamination and non-local audio.
- Independently verifiable fields are limited to file integrity, decoded
  duration, sample rate/channels, constructed onset/tempo, annotated
  reference-domain tempo, requested tempo intent, instrument identity, technical
  usability and constructed mixture composition. Role, perceived timbre, key,
  perceptual loop quality, no-vocals, isolation, perceptual mixture audibility
  and generated-domain accuracy remain unsupported.
- No acquisition, rendering, inference, listening or annotation collection was
  performed. Large audio remains outside Git; the artifact directory contains
  JSON only.

## Interpretation and limits

The release verification establishes package integrity and deterministic replay
of saved evidence, not musical accuracy. Every published limitation distinguishes
physical/construction or documented metadata truth from perceptual claims:
file integrity, decoded duration, constructed tempo, MIDI program identity and
technical usability are physical/metadata facts; role, perceived timbre, key,
isolation, no-vocals, perceptual loop quality, perceptual mixture audibility and
generated-domain musical accuracy are perceptual claims that remain unsupported.
FSLD annotations are reference-domain metadata, not independent perceptual truth,
and only 1,816/9,486 full rows have eligible BPM and 1,105/9,486 eligible role.
The 192 generated outcomes were already inspected; prompt labels are intent.
CLAP was pretrained on AudioSet/LAION and shares its representation with
retrieval, so model agreement is not independent evidence. Role and
perceived-timbre accuracy on generated audio remain unresolved without listening
or independent perceptual annotation. The resource estimates are proposals;
renderer and external-source choices remain TASK-041 decisions.

## Review state

[PR #95](https://github.com/valeesGB/MUSA/pull/95) is open for review against
`dev/rm-004-automatic-evaluation`; issue #88 remains open. The task, registry,
roadmap and project status record the audit evidence and review state.
