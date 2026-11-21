# TASK-057 · Render and audit the controlled synthetic corpus

| Field | Value |
| --- | --- |
| ID | TASK-057 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | todo |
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

- [ ] Development rerenders are bit-identical and effect-specific DSP fixtures pass before held-out rendering.
- [ ] All 375 attempts are reconciled with verified WAV and decoded PCM SHA-256 hashes and fixed frame counts across effect variants of every stem.
- [ ] All blocking audit gates clear (zero missing renders, hash failures, cross-split duplicates, or conflicting labels on identical audio).

## Verification evidence

Not started.

## Blockers and next action

- Blockers: none (TASK-056 complete).
- Next action: implement the CPU renderer and effect DSP fixtures against the frozen `controlled-synthetic-v1` protocol.

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[TASK-056](TASK-056-controlled-synthetic-protocol.md),
[Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered TASK-057.
