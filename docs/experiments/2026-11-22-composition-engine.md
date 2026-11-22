# 2026-11-22 · RM-009 lightweight deterministic composition engine verification

## State

Recorded offline software verification for [TASK-066](../tasks/TASK-066-lightweight-composition-engine.md)
(RM-009 Milestone 3). Verifies `src/musa/composition/engine.py` and the
`timeline_to_load_loops_payload` helper in `src/musa/mcp/arrangement.py`.

## Environment and revision

- **Date:** 2026-11-22
- **Branch:** `issue-144-composition-engine` (stacked on `issue-143-llm-query-planner` `84e8ca3`)
- **Python:** CPython `3.12.12`, `pytest 9.2.0` (`.venv`)

## Commands executed

```sh
uv run --no-sync pytest \
  tests/test_composition_engine.py \
  tests/test_reaper_arrangement.py \
  tests/test_composition_contracts.py \
  tests/test_query_planner.py -v
```

## Observed results

- `tests/test_composition_engine.py`: `4/4` passed (`14/14` combined with `test_reaper_arrangement.py`, `test_composition_contracts.py`, and `test_query_planner.py` in `0.94 s`), covering:
  - WAV duration probing (`soundfile.info` on FLOAT WAV and stdlib `wave` PCM-16) and half/1x/2x playrate selection matching `xDarkzx/Reaper-MCP`.
  - Deterministic `playrate_aware` vs. `top1` candidate selection and canonical `(rank, sample_id)` tie-breaking.
  - Multi-section bar-grid offsets (`position_sec`), short-loop `duplicate_count` tiling, long-loop `trim_length_sec` trimming, exact integer-bar fit, default per-role mix levels with planner overrides, and `timeline_to_load_loops_payload` serialization.
  - Strict failure accounting (`no_eligible_loops`, `missing_audio_file`, `missing_role_response`) without fabricating loop placements or relaxing constraints.
  - Backwards compatibility of `bars_to_seconds`, `build_load_loops_plan`, and `render_client_config`.

## Limits

- Offline deterministic scheduling verification only; `musa-compose` CLI + MCP helper wiring (`TASK-067`) and live REAPER 7.84 execution (`TASK-068`) follow next.
