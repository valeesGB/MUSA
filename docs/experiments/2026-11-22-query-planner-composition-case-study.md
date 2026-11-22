# 2026-11-22 · RM-009 end-to-end query planner and composition case study

## State

Recorded live workflow demonstration for [TASK-068](../tasks/TASK-068-e2e-composition-case-study.md)
(RM-009 Milestone 5). Captures a single natural-language prompt -> QueryPlanner ->
multimodal CLAP + BM25 hybrid retrieval over all 400 audited FSLD proxy loops ->
Lightweight Composition Engine (multi-section 8-bar arrangement with tiling and default
role mix) -> live macOS REAPER 7.84 timeline -> natural-language listen-and-revise swap
preserving frozen tracks, plus an impossible-constraint negative control.

Establishes **end-to-end workflow feasibility and deterministic timeline compliance only**;
makes no claim about perceived musical quality, stylistic coherence, or human evaluation.

## Environment and pinned revisions

- **Date:** 2026-11-22
- **Branch base:** `issue-145-compose-cli-mcp` (`5eee54d`)
- **Host OS / Arch:** macOS (Apple Silicon `arm64`)
- **DAW:** REAPER `7.84` (`/Applications/REAPER.app/Contents/MacOS/REAPER`), isolated `-cfgfile` sandbox (`bridge_connect_sec = 0.12 s`)
- **MUSA MCP server:** `musa.mcp.server` (`CPython 3.12.12`, `torch==2.5.1`, `laion-clap` @ `1fd4c37d`, `mcp==1.30.0`), exposing 3 read-only tools (`musa_catalog_status`, `musa_compose_plan`, `musa_retrieve`)
- **CLAP checkpoint:** `music_audioset_epoch_15_esc_90.14.pt` (CPU cross-device verification passed: `encoder_loaded: true`, `encoder_verified: true`)
- **Audio corpus:** All **400** audited FSLD proxy WAVs indexed in `data/processed/clap_proxy_v1/` (kept locally outside Git)
- **REAPER MCP server:** `xDarkzx/Reaper-MCP` `v0.8.3` (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`, Apache-2.0), frozen 18-tool `musa-v1` allowlist (`configs/reaper_mcp/musa-reaper-profile.json`, verified `18/18` registered)
- **Planner backend:** Deterministic `MockPlannerBackend` (`mock-planner-v1-case-study`), exercising the exact `QueryPlanner` validation and revision-freeze pipeline without requiring live LLM API keys on the workstation. Live OpenAI-compatible HTTP execution uses the identical script with `--planner-backend openai` and `MUSA_LLM_*` environment variables (documented in [reproduction guide v1](../design/query-planner-composition-reproduction-v1.md)).

## Command executed

```sh
PYTHONPATH="$(pwd)/src" /tmp/musa-live-demo/venv-musa/bin/python \
  scripts/run_composition_case_study.py \
  --bundle "$(pwd)/data/processed/clap_proxy_v1" \
  --audio-root "$(pwd)" \
  --catalog proxy \
  --checkpoint "$(pwd)/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --device cpu \
  --planner-backend mock \
  --selection-mode playrate_aware \
  --musa-python /tmp/musa-live-demo/venv-musa/bin/python \
  --reaper-python /tmp/musa-live-demo/reaper-mcp/.venv/bin/python \
  --launch-reaper-sandbox \
  --lua-bridge /tmp/musa-live-demo/reaper-mcp/repo/reaper_scripts/reaper_mcp_server.lua \
  --sandbox-dir /tmp/musa-task068-reaper-sandbox \
  --output-dir docs/experiments/artifacts/composition-case-study-v1
```

## Case study walkthrough

### Stage 1 — Initial multi-section arrangement (`v1`, 8 bars @ 120 BPM, key `C`)

- **Single natural-language prompt:** *"Create an 8-bar 120 BPM C-major electronic groove: 4-bar intro with punchy rhythmic drums and mellow electric keyboard chords, followed by a 4-bar main groove adding a warm deep bassline."*
- **Multimodal hybrid retrieval (`musa:strict-hybrid-v1`, `candidate_count = 400`):**
  - `drums` (`text="punchy rhythmic drum beat loop"`, `bpm=120±5%`): rank 1 `fsld:188551` (`188551.wav`, `120.0 BPM`, `raw=8.000 s`, `dense=0.3690`, `bm25=2.6548`, `fused=0.0304`).
  - `keys` (`text="mellow electric keyboard chords loop"`, `bpm=120±4%`, `key="C"`): rank 1 `fsld:149283` (`149283.wav`, `120.0 BPM`, `raw=2.500 s`, `dense=0.1015`, `bm25=0.2217`, `fused=0.0323`).
  - `bass` (`text="warm deep bass groove loop"`, `bpm=120±4%`, `key="C"`): rank 1 `fsld:45984` (`45984.wav`, `120.0 BPM`, `raw=5.914 s`, `dense=0.2284`, `bm25=1.5526`, `fused=0.0325`).
- **Composition Engine (`playrate_aware` vs. `top1` + `musa_compose_plan` parity):**
  - `playrate_aware` and `top1` agreed across all three roles because rank-1 hits were all exact `120.0 BPM` (`effective_playrate = 1.0000`).
  - `musa_compose_plan` called over live MCP `stdio` matched local `compose_timeline` identically.
  - Scheduled 5 section placements (`intro` `0.0–8.0 s`: `drums`, `keys`; `groove` `8.0–16.0 s`: `drums`, `bass`, `keys`), auto-tiling `keys` (`2.500 s` loop) with `duplicate_count = 2` per 8-second section (`9` total REAPER items), and applied default role mix (`drums 0.0 dB / pan 0.0`, `keys -2.0 dB / pan -0.15`, `bass -3.0 dB / pan 0.0`).

### Stage 2 — Natural-language listen-and-revise (`v2`)

- **Revision prompt:** *"Keep the drums and keys frozen, swap the bassline for an electronic synth jam groove, and bring the keys down to -4 dB."*
- **Observed behavior:**
  - `drums` and `keys` marked `frozen = true`; cached retrieval hits reused and all 8 existing `drums`/`keys` REAPER items verified **bit-for-bit unchanged** in filename, position, length, and playrate.
  - `bass` re-queried (`text="electronic synth jam groove 120bpm"`, `bpm=120±4%`, `key="C"`), swapping from `fsld:45984` to **`fsld:67193`** (`67193.wav`, `120.0 BPM`, exact `4.000 s` = 2 bars, `dense=0.3026`, `bm25=5.1737`, `fused=0.0328`).
  - Composition Engine automatically scheduled `duplicate_count = 1` on `67193.wav` to tile bars 4–8 cleanly (`8.000 s` and `12.000 s`; `10` total REAPER items), while lowering `keys` to **`-4.0 dB`** (preserving `pan = -0.15`).

### Stage 3 — Negative control (impossible tempo constraint)

- **Prompt:** *"Create a 4-bar 99999 BPM C-major solo bass groove."*
- **Observed behavior:** `musa_retrieve` returned `results = []` with complete BPM/role diagnostics (`passed = 0, failed = 400` on BPM); `compose_timeline` emitted `placements = []` and `CompositionError(role='bass', code='no_eligible_loops')`; REAPER session readback confirmed `track_count = 3` and `item_count = 10` completely unchanged before vs. after.

### REAPER 7.84 timeline readback summary (v1 vs. v2)

| Stage | Track 0 (`drums`) | Track 1 (`keys`) | Track 2 (`bass`) | Total items | Saved `.rpp` |
| --- | --- | --- | --- | ---: | --- |
| **v1 (initial)** | `0.0 dB`, `pan 0.0`: `188551.wav` (`8.000 s`, `rate=1.0`) @ `0.0 s`, `8.0 s` | `-2.0 dB`, `pan -0.15`: `149283.wav` (`2.500 s`, `rate=1.0`) @ `0.0, 2.5, 5.0, 8.0, 10.5, 13.0 s` | `-3.0 dB`, `pan 0.0`: `45984.wav` (`5.914 s`, `rate=1.0`) @ `8.0 s` | 9 | [session_v1_initial.rpp](artifacts/composition-case-study-v1/session_v1_initial.rpp) |
| **v2 (revised)** | **Frozen (unchanged)** | **Frozen items (unchanged)**; level updated to **`-4.0 dB`** (`pan -0.15`) | `-3.0 dB`, `pan 0.0`: **`67193.wav` (`4.000 s`, `rate=1.0`) @ `8.0 s`, `12.0 s`** | 10 | [session_v2_revised.rpp](artifacts/composition-case-study-v1/session_v2_revised.rpp) |

## Saved artifacts (sanitized text only; zero raw audio or private paths in Git)

All 12 files under `docs/experiments/artifacts/composition-case-study-v1/` passed automated `/Users/` leak verification:

- [arrangement_plan_v1.json](artifacts/composition-case-study-v1/arrangement_plan_v1.json), [arrangement_plan_v2.json](artifacts/composition-case-study-v1/arrangement_plan_v2.json)
- [retrieval_responses_v1.json](artifacts/composition-case-study-v1/retrieval_responses_v1.json), [retrieval_responses_v2.json](artifacts/composition-case-study-v1/retrieval_responses_v2.json)
- [composition_timeline_v1.json](artifacts/composition-case-study-v1/composition_timeline_v1.json), [composition_timeline_v1_top1.json](artifacts/composition-case-study-v1/composition_timeline_v1_top1.json), [composition_timeline_v2.json](artifacts/composition-case-study-v1/composition_timeline_v2.json)
- [session_v1_readback.json](artifacts/composition-case-study-v1/session_v1_readback.json), [session_v2_readback.json](artifacts/composition-case-study-v1/session_v2_readback.json)
- [session_v1_initial.rpp](artifacts/composition-case-study-v1/session_v1_initial.rpp), [session_v2_revised.rpp](artifacts/composition-case-study-v1/session_v2_revised.rpp)
- [negative_control_impossible.json](artifacts/composition-case-study-v1/negative_control_impossible.json)

## Limitations

- **Deterministic planner fixture used in recorded run:** Because no live LLM API key was active on the workstation, the recorded case study executed with `--planner-backend mock` (`MockPlannerBackend`); live HTTP OpenAI-compatible calls are verified offline in `tests/test_query_planner.py` and supported directly via `--planner-backend openai` + `MUSA_LLM_*`.
- **No perceptual musical-quality claim:** Passing readback checks demonstrates deterministic orchestration, strict constraint compliance, bar-grid tiling, and non-destructive revision only; aesthetic quality and musical cohesion require human listening.
- **Acoustic descriptors unloaded:** As in `TASK-062`, the 400-loop proxy dense bundle ran with `descriptors_loaded: false`; `QueryPlanner` automatically guards against emitting acoustic descriptor bounds until a descriptor manifest is supplied.

See [Query planner and lightweight composition engine reproduction guide v1](../design/query-planner-composition-reproduction-v1.md) for clean-machine reproduction instructions.
