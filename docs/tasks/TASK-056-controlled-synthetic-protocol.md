# TASK-056 · Freeze the controlled synthetic benchmark protocol

| Field | Value |
| --- | --- |
| ID | TASK-056 |
| Parent roadmap | [RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md) |
| Status | done |
| Created | 2026-11-21 |
| Updated | 2026-11-21 |
| Dependencies | none |

## Objective

Freeze the RM-007 protocol prospectively before any rendering or retrieval
inference, covering the 25 dry profiles, 125 canonical prompts and recipes,
seed splits, CPU synthesis pins, inherited retriever pins, relevance rules, and
scoring rules (RM-007 Milestone 1).

## Prerequisites and constraints

- Follow [Issue #116](https://github.com/valeesGB/MUSA/issues/116) requirements
  and reuse the pinned RM-005/RM-006 retrieval models (`CLAP`, `MuQ-MuLan Large`,
  `CLaMP 3 SAAS`) without modifying prior benchmark artifacts.
- Keep `benchmarks/controlled-synthetic-v1/` verifiable offline without loading
  model weights.

## Implementation steps

1. Define the 25 dry profiles (`5` percussion loops, `4` percussion one-shots,
   `4` synth bass loops, `4` synth bass one-shots, `4` synth pluck loops, `4`
   synth pluck one-shots) with exact integer 48 kHz frame counts and frozen
   NumPy/SciPy dry-synthesis parameters.
2. Cross the 25 profiles with the 5 production effects (`dry`, `hall_reverb`,
   `delay`, `low_pass`, `overdrive`), freezing one bijective canonical English
   prompt per condition, 375 scheduled attempts (`125` dev seed `300`, `250`
   held-out seeds `301` and `302`), and 125 canonical queries.
3. Freeze CPU synthesis pins ([synth.lock](../../requirements/rm007/synth.lock)),
   inherited retriever pins, effect DSP parameters, relevance rules, and
   scoring definitions; checksum all 11 protocol inputs in `SHA256SUMS` and
   verify with automated tests.

## Deliverables

- [Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md)
- [Frozen inputs and SHA256SUMS](../../benchmarks/controlled-synthetic-v1/)
- [CPU synthesis pin](../../requirements/rm007/synth.lock)
- [Protocol contracts and loader](../../src/musa/generated/controlled_synthetic.py)
- [Protocol verification script](../../scripts/freeze_controlled_synthetic_protocol.py)
- [Protocol unit tests](../../tests/test_controlled_synthetic_protocol.py)

## Acceptance criteria

- [x] The frozen grid crosses 25 dry profiles (`5+4` percussion, `4+4` synth bass, `4+4` synth pluck) with 5 effects for 125 unique conditions and 375 attempts (`125` dev seed `300`, `250` held-out seeds `301`/`302`).
- [x] One canonical English prompt per condition maps bijectively to its render recipe and matches exactly 2 held-out clips (and 10 matched-profile effect-only candidates).
- [x] Recipes, prompts, splits, synthesis/model pins, and scoring rules are checksummed and verified offline before rendering.

## Verification evidence

- Verified on `2026-11-21` from repository root:
  - `shasum -a 256 -c benchmarks/controlled-synthetic-v1/SHA256SUMS` — all 11 entries `OK`.
  - `uv run --no-sync python -m scripts.freeze_controlled_synthetic_protocol` — confirmed `25` profiles, `125` conditions, `125` dev / `250` held-out attempts, `125` queries, `held_out_matches_per_query: [2]`, `effect_only_pool_sizes: [10]`.
  - Receipt SHA-256: `f6ad445d5bc003c6415be323c7251072d9b30e84d330ad29075dd5559d54a4b6`.
  - `uv run --no-sync pytest tests/test_controlled_synthetic_protocol.py -v` — 4/4 passed; full suite `uv run --no-sync pytest tests -q` — 344 passed (2 existing warnings).
- Tracking: [Issue #116](https://github.com/valeesGB/MUSA/issues/116) · [PR #132](https://github.com/valeesGB/MUSA/pull/132) (open against `main`, branch `dev/rm-007-task-056-protocol`).

## Blockers and next action

- Blockers: none.
- Next action: begin [TASK-057](TASK-057-controlled-synthetic-corpus.md) to implement the deterministic NumPy/SciPy renderer, verify dev rerenders and effect fixtures, and render/audit all 375 clips.

## Related files and memory

[RM-007](../roadmaps/RM-007-controlled-synthetic-retrieval.md),
[Controlled synthetic protocol v1](../evaluation/controlled-synthetic-protocol-v1.md),
and the [task registry](index.md).

## Change history

- 2026-11-21 — Registered and completed TASK-056 protocol freeze and verification.
