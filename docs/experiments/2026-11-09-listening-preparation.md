# TASK-035 blinded listening preparation

## State

Recorded package preparation and synthetic verification. No annotation responses
or listener validation were acquired.

## Updated

2026-11-09.

## Related records

[TASK-035](../tasks/TASK-035-listening-preparation.md),
[package design](../design/generated-listening-v1.md),
[collection audit](2026-11-09-generated-collection.md),
[frozen protocol](../evaluation/generated-audio-protocol-v1.md).

## Inputs and commands

The exporter read the audited 48-attempt bundle at `data/generated/primary-v1`,
the local read-only archive receipt and the recorded audit. It independently checked
the archive checksum, exact manifest digest, all bundle records, every original WAV
hash and decoded PCM before preparing a separate ignored output directory.

```sh
uv run python scripts/validate_generated_plan.py
uv run musa-generated-listening export \
  --bundle data/generated/primary-v1 \
  --snapshot-receipt docs/experiments/artifacts/generated-collection-v1/snapshot.json \
  --audit docs/experiments/artifacts/generated-collection-v1/audit.json \
  --output output/generated-listening-v1 --seed 20261109
uv run musa-generated-listening verify output/generated-listening-v1
uv run pytest tests/test_generated_listening.py tests/test_generated_analysis.py tests/test_generated_collection_audit.py -q
uv run pytest -q
git diff --check
```

## Recorded observations

- Plan remains frozen at 48 attempts, 24 families and 12 role intents per role.
- All 48 attempts are usable originals; technical failures are 0. Census inclusion
  probability is 1.0. The analysis receipt contains role, tempo, timbre, condition,
  seed and connected analysis-group counts. Every role/tempo/timbre/seed condition
  is represented.
- Listener output contains 48 byte-identical WAV copies, 48 empty response
  templates, instructions and shuffled opaque presentation order. Package checksum:
  `317aecb324b1a90257a9d05c5c6c3b8c907282b947477d756a5301c746bddc62`.
  Source manifest: `3a32e4e0d212a901f2bcabff8b8175cf93781f9238cd801942be924e8f977cff`.
- The analysis map is in the ignored local output at
  `output/generated-listening-v1/analysis`, mode `0700`; its files are mode `0600`.
  Mapping and presentation order reproduced identically in a second seeded export.
  Verification rejects existing destinations, bad source hashes, incomplete audit,
  unexpected listener files, modified audio and response identity/schema mismatch.
- Synthetic converter tests cover scalar known role, multiple roles, explicit
  absent/unknown role observations, unknown tempo/key, malformed/duplicate/unknown
  response IDs, and conflicting BPM observations. Conflicting observations imported
  with an accepted fixture review remain unresolved; no review is created by the
  converter. Resource-gate tests use only synthetic resources.
- Final verification: 26 focused generated listening/analysis/audit tests and 304
  full-suite tests passed. Two existing warnings remain (Starlette/httpx deprecation
  and the short-signal librosa FFT warning). Frozen plan validation and
  `git diff --check` passed.
- Resource addendum remains an unapproved template. No listeners, real responses,
  agreement statistics, accepted reviews or classifier-validation conclusions are
  claimed. TASK-037 owns approval and actual acquisition.

## Limits

The private analysis mapping and response work directory are local ignored artifacts,
not committed or distributed. Filesystem permissions and checksums support local
handling and integrity; they do not establish listener blinding or competence.
No human annotation, budget or validation evidence is present.
