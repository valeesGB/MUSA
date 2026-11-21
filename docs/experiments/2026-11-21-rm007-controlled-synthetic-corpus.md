# RM-007 controlled synthetic corpus render and audit

## State

Recorded deterministic CPU synthesis and technical audit for
[TASK-057](../tasks/TASK-057-controlled-synthetic-corpus.md).

## Updated

2026-11-21.

## Reproduction

Use the [frozen protocol](../evaluation/controlled-synthetic-protocol-v1.md) and
pinned CPU synthesis stack ([synth.lock](../../requirements/rm007/synth.lock):
`numpy==1.26.4`, `scipy==1.17.1`, `soundfile==0.13.1`, Python `3.12.12`).

```sh
root=data/generated/controlled-synthetic-v1
portable=docs/experiments/artifacts/controlled-synthetic-v1-corpus
shasum -a 256 -c benchmarks/controlled-synthetic-v1/SHA256SUMS
uv run --no-sync python -m scripts.freeze_controlled_synthetic_protocol
uv run --no-sync python -m scripts.render_controlled_synthetic_corpus \
  "$root" --render --write-audit --publish "$portable"
uv run --no-sync python -m scripts.render_controlled_synthetic_corpus "$root"
shasum -a 256 -c "$portable/SHA256SUMS"
```

The [portable corpus evidence](artifacts/controlled-synthetic-v1-corpus/)
contains all 375 reconciled attempts (`ledger.json`), audit findings
(`audit.json`), pinned renderer settings (`renderer-configuration.json`), and
`SHA256SUMS`. The 375 local WAV files (`227 MiB`) remain outside Git under
`data/generated/controlled-synthetic-v1/objects/`.

## Observations

- **Pre-held-out checks:** Effect-specific acoustic fixtures passed across
  percussion (`perc-shot-02`, `perc-loop-02`), synth bass (`bass-shot-01`), and
  synth pluck (`pluck-shot-01`), verifying low-pass high-frequency attenuation,
  overdrive crest-factor compression, hall reverb and delay one-shot tail
  energy, distinct PCM hashes across all 5 effects, and exact frame-count
  parity. Development rerender verification confirmed bit-identical timestamp-free
  IEEE `FLOAT` WAV and decoded PCM SHA-256 hashes across all 125 development
  clips (`seed 300`) before rendering held-out seeds `301` and `302`.
- **Render yield and timing:** All `375 / 375` attempts (`125` development,
  `250` held out) rendered deterministically in `5.02 s` on CPU (`227 MiB`
  local bundle).
- **Separate audit pass:** Re-reading every local WAV via `soundfile` confirmed
  `375 / 375` usable `48,000 Hz` mono IEEE `FLOAT` WAV clips, exact expected
  frame counts (`240000`, `192000`, `180000`, `160000` for loops; `120000` for
  one-shots), fixed frame counts across all 5 effect variants of every
  `(profile_id, seed)` stem, `0` WAV or PCM collisions, `0` cross-split
  duplicates, `0` conflicting labels, and `0` hash failures.
- **Receipts:**
  - `ledger_sha256`: `91d6dc7d4644707e2a8faad95786657d77075f459a75186fd1953a77277e27e0`
  - `configuration_sha256`: `3fb92a65d33cb8186d812cc522e955853ab5b4ea3de7b23e15f98963020ff693`
  - `eligible_for_scoring`: `true`

## Limits

This corpus is synthesized deterministically on CPU from frozen recipes. Labels
and effect presence reflect recipe-defined signal processing; perceived realism
remains unmeasured.
