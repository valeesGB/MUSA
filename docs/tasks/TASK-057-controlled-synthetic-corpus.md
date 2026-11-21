# TASK-057 · Render and audit the controlled synthetic corpus

| Field | Value |
| --- | --- |
| ID | TASK-057 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | done |
| Created | 2026-11-21 |
| Updated | 2026-11-21 |
| Dependencies | TASK-056 |

## Objective

Implement the deterministic NumPy/SciPy CPU synthesis and effect pipeline
against the frozen RM-007 protocol, verify development rerenders and
effect-specific fixtures, render all 375 clips locally, and publish the
portable recipe ledger and audit findings (RM-007 Milestone 2).

## Prerequisites and constraints

- Frozen [RM-007 protocol](../evaluation/controlled-synthetic-protocol-v1.md)
  and verified `benchmarks/controlled-synthetic-v1/SHA256SUMS` from
  [TASK-056](TASK-056-controlled-synthetic-protocol.md).
- Render one deterministic dry stem per `(profile_id, seed)` at `48 kHz` mono
  `FLOAT` WAV (`2` bars per loop, `2.5 s` per one-shot), derive all 5 effect
  variants from that dry stem with identical frame counts, and keep WAVs local.

## Implementation steps

1. Implement deterministic dry synthesis and effect DSP processors using
   pinned `numpy`, `scipy`, and `soundfile`.
2. Add effect-specific acoustic fixtures and development rerender determinism
   checks (bit-identical WAV and decoded PCM SHA-256 hashes).
3. Render all 375 attempts (`125` dev, `250` held out), publish the portable
   recipe ledger with WAV/PCM hashes, and run all blocking audit gates.

## Deliverables

- Deterministic CPU renderer, effect DSP pipeline, and ledger/audit modules.
- Automated tests covering effect fixtures, frame-count parity, determinism, and blocking audit gates.
- Dated corpus audit experiment note and portable recipe ledger (WAVs kept local).

## Acceptance criteria

- [x] Development rerenders are bit-identical and effect-specific DSP fixtures pass before held-out rendering.
- [x] All 375 attempts are reconciled with verified WAV and decoded PCM SHA-256 hashes and fixed frame counts across effect variants of every stem.
- [x] All blocking audit gates clear (zero missing renders, hash failures, cross-split duplicates, or conflicting labels on identical audio).

## Verification evidence

- Recorded in [RM-007 corpus audit](../experiments/2026-11-21-rm007-controlled-synthetic-corpus.md) and [portable corpus artifacts](../experiments/artifacts/controlled-synthetic-v1-corpus/).
- Rendered and audited `375 / 375` usable `48 kHz` mono `FLOAT` WAVs (`125` dev, `250` held out; `5.02 s` CPU wall time; `227 MiB` local bundle kept outside Git).
- `dev_rerender_verified: true`, `effect_fixtures_verified: true`, `collisions: 0`, `eligible_for_scoring: true`.
- `ledger_sha256`: `91d6dc7d4644707e2a8faad95786657d77075f459a75186fd1953a77277e27e0`.
- `shasum -a 256 -c docs/experiments/artifacts/controlled-synthetic-v1-corpus/SHA256SUMS` — 3/3 `OK`.
- `uv run --no-sync pytest tests/test_controlled_synthetic_corpus.py -v` — 10/10 passed.
- Tracking: [Issue #116](https://github.com/valeesGB/MUSA/issues/116) · [PR #134](https://github.com/valeesGB/MUSA/pull/134) (open against `dev/rm-007-task-056-protocol`, branch `dev/rm-007-task-057-corpus`).

## Blockers and next action

- Blockers: none.
- Next action: proceed to [TASK-058](TASK-058-controlled-synthetic-retrieval.md).

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-056](TASK-056-controlled-synthetic-protocol.md),
[Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered TASK-057.
