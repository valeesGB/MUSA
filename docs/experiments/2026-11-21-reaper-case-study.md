# 2026-11-21 · Qualitative MUSA + REAPER MCP case study (v1)

## State

Recorded qualitative workflow demonstration for
[TASK-062](../tasks/TASK-062-reaper-case-study.md) (RM-008 Milestone 4).
Captures an end-to-end multitrack retrieval, REAPER 7.84 timeline placement,
and listen-and-revise bass track swap with saved JSON receipts and `.rpp`
project snapshots. Establishes **workflow feasibility only**; makes no claim
about perceived musical quality, stylistic relevance, or human evaluation.

## Environment and pinned revisions

- **Date:** 2026-11-22 (re-run with live multimodal CLAP + BM25 hybrid retrieval over all 400 audited FSLD proxy loops, replacing the initial 2026-11-21 constraint-only 16-loop run)
- **Branch base:** `issue-130-reaper-case-study` (`58309d1`)
- **Host OS / Arch:** macOS (Apple Silicon `arm64`) for live `musa-mcp` CPU text encoding + REAPER 7.84 execution; `valerio-ws` (`NVIDIA GeForce RTX 4070`, `torch 2.5.1+cu124`) used to extract the portable 400-loop CLAP dense bundle (`[400, 512]`, `0` failures)
- **DAW:** REAPER `7.84` (`/Applications/REAPER.app/Contents/MacOS/REAPER`),
  isolated `-cfgfile` sandbox
- **MUSA MCP server:** `musa.mcp.server` (`CPython 3.12.12`, `torch==2.5.1`,
  `laion-clap` @ `1fd4c37d`, `mcp==1.30.0`), pinned CLAP checkpoint
  `music_audioset_epoch_15_esc_90.14.pt` (SHA-256
  `fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd`), CPU
  cross-device verification passed (`encoder_loaded: true`,
  `encoder_verified: true`)
- **REAPER MCP server:** `xDarkzx/Reaper-MCP` `v0.8.3`
  (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`, Apache-2.0), restricted to the
  frozen 18-tool `musa-v1` allowlist profile
  (`configs/reaper_mcp/musa-reaper-profile.json`, verified `18/18` registered)
- **Audio source:** All **400** real FSLD proxy WAV files under
  `data/raw/fsld/proxy/audio/` indexed in a portable CLAP dense bundle
  (`data/processed/clap_proxy_v1/`, kept locally outside Git)

## Command executed

```sh
PYTHONPATH="$MUSA_ROOT/src" /tmp/musa-clap-mcp-venv/bin/python \
  scripts/run_reaper_case_study.py \
  --bundle "$MUSA_ROOT/data/processed/clap_proxy_v1" \
  --audio-root "$MUSA_ROOT" \
  --catalog proxy \
  --checkpoint "$MUSA_ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --device cpu \
  --musa-python /tmp/musa-clap-mcp-venv/bin/python \
  --reaper-python /tmp/musa-task062-reaper/.venv/bin/python \
  --project-bpm 120.0 \
  --launch-reaper-sandbox \
  --lua-bridge /tmp/musa-task062-reaper/repo/reaper_scripts/reaper_mcp_server.lua \
  --sandbox-dir /tmp/musa-task062-reaper-sandbox \
  --output-dir docs/experiments/artifacts/reaper-case-study-v1
```

## Case study walkthrough: 120 BPM C-major 3-track groove + bass swap

1. **Multimodal hybrid retrieval (`musa_retrieve` over MCP `stdio`, `musa:strict-hybrid-v1`, `candidate_count=400`, `encoder_loaded=true`, `encoder_verified=true`):**
   - `drums` (`text="punchy rhythmic drum beat loop"`, `role="drums"`, `bpm_target=125.0`, `bpm_tolerance=0.02`, `top_k=3`) → rank 1: `fsld:264751` (`264751.wav`, annotated `125.0 BPM`, `dense=0.3223`, `bm25=3.2669`, `fused=0.0320`).
   - `bass` (`text="warm deep bass groove loop"`, `role="bass"`, `bpm_target=120.0`, `bpm_tolerance=0.04`, `key="C"`, `top_k=3`) → rank 1: `fsld:45984` (`45984.wav`, `120.0 BPM`, key `C`, `dense=0.2284`, `bm25=1.5526`, `fused=0.0325`); rank 2: `fsld:67193` (`67193.wav`, `120.0 BPM`, key `C`, `dense=0.2679`, `bm25=1.1858`, `fused=0.0325`).
   - `keys` (`text="mellow electric keyboard chords loop"`, `role="keys"`, `bpm_target=120.0`, `bpm_tolerance=0.04`, `key="C"`, `top_k=3`) → rank 1: `fsld:149283` (`149283.wav`, `120.0 BPM`, key `C`, `dense=0.1015`, `bm25=0.2217`, `fused=0.0323`).
2. **Initial multitrack arrangement (`session_v1_initial.rpp`, bridge connected in `5.81 s`, `18/18` tools):**
   - `load_loops(project_bpm=120.0, match_tempo=True)` created tracks `drums`, `bass`, and `keys` and inserted all three WAVs with zero errors. `fsld:264751` (`125.0 BPM`) was automatically pitch-preserved time-stretched to **`playrate = 0.96`** (`length = 2.0 s`).
   - `item_duplicate(item_index=0, count=1, spacing_sec=0.0)` extended the 1-bar drum loop to 2 bars (`0.0 s` and `2.0 s`).
   - `track_set_volume(track_index=1, volume_db=-3.0)` trimmed the `bass` track level to `-3.0 dB`.
3. **Listen-and-revise bass swap (`session_v2_revised.rpp`):**
   - Inspected `bass` track (`item_get_all(track_index=1)`), deleted rank-1 `fsld:45984` via `item_delete`, and inserted rank-2 `fsld:67193` (`67193.wav`, `120.0 BPM`, key `C`, exact `4.0 s` = 2 bars) via `load_loops`.
   - REAPER readback confirmed `"bass"` track reuse (`tracks_reused: ["bass"]`), preserved `-3.0 dB` track mix (`volume_db: -3`), and untouched `drums` and `keys` items.

### Timeline readback summary (before vs. after revision)

| Stage | Track 0 (`drums`, `0.0 dB`) | Track 1 (`bass`, `-3.0 dB`) | Track 2 (`keys`, `0.0 dB`) | Saved `.rpp` |
| --- | --- | --- | --- | --- |
| **v1 (initial)** | `264751.wav` @ `0.0 s` & `2.0 s` (`len=2.0 s`, `rate=0.96`) | `45984.wav` @ `0.0 s` (`len=5.914 s`, `rate=1.0`) | `149283.wav` @ `0.0 s` (`len=2.5 s`, `rate=1.0`) | [session_v1_initial.rpp](artifacts/reaper-case-study-v1/session_v1_initial.rpp) |
| **v2 (revised)** | Unchanged (`264751.wav` ×2, `rate=0.96`) | **`67193.wav` @ `0.0 s` (`len=4.0 s`, `rate=1.0`)** | Unchanged (`149283.wav`, `rate=1.0`) | [session_v2_revised.rpp](artifacts/reaper-case-study-v1/session_v2_revised.rpp) |

## Saved artifacts (sanitized text only; no raw audio in Git)

- [retrieval_responses.json](artifacts/reaper-case-study-v1/retrieval_responses.json) — exact `musa_catalog_status` (`candidate_count=400`, `encoder_loaded=true`, `encoder_verified=true`) and multimodal `musa_retrieve` outputs (CLAP dense + BM25 + RRF fused scores) for all three roles.
- [session_v1_readback.json](artifacts/reaper-case-study-v1/session_v1_readback.json) — REAPER 7.84 `project_get_info`, `track_get_all`, `item_get_all`, and tool receipts for v1.
- [session_v2_readback.json](artifacts/reaper-case-study-v1/session_v2_readback.json) — REAPER 7.84 readback and revision receipts after swapping `bass` from `fsld:45984` to `fsld:67193`.
- [session_v1_initial.rpp](artifacts/reaper-case-study-v1/session_v1_initial.rpp) and [session_v2_revised.rpp](artifacts/reaper-case-study-v1/session_v2_revised.rpp) — real REAPER 7.84 project files (`<MUSA_ROOT>` placeholder substituted for portability).

## Limitations, upstream quirks, and future direction

- **No perceptual musical-quality claim:** This demonstration verifies editable multitrack multimodal retrieval, tempo stretching, and non-destructive track revision in REAPER. Musical compatibility, groove cohesion, and subjective quality remain unassessed and require human listening.
- **Catalog scope & acoustic descriptors:** The live run queried all 400 real FSLD proxy loops with CLAP + BM25 hybrid retrieval (`descriptors_loaded: false`); acoustic-descriptor filtering (`lfer`, `spectral_centroid_hz`, `rms_mean`) and full-catalog (~9.5k) scaling use the same MCP contract when descriptor manifests and full dense bundles are supplied.
- **Pre-split role prompts (pending LLM decomposition layer):** The script supplies pre-split per-role prompts (`drums`, `bass`, `keys`); linking MUSA's upcoming user-prompt decomposition LLM into `TASK-061`'s `musa_retrieve` -> `build_load_loops_plan` handoff is tracked in [REAPER MCP integration design v1](../design/reaper-mcp-integration-v1.md#planned-future-integration-llm-prompt-decomposition-layer---task-061-arrangement-handoff).
- **Upstream REAPER MCP quirks observed across RM-008:**
  1. `xDarkzx/Reaper-MCP` requires `-m reaper_mcp.main` rather than `-m reaper_mcp`.
  2. `project_new` calls REAPER action `40023`, which blocks the Lua bridge with a modal save dialog on dirty sessions (removed in the tightened 18-tool allowlist).
  3. Multi-track `load_loops` batches emit separate REAPER undo steps (`project_undo(steps=N)` needed for full batch rollback).
  4. `item_insert_media` does not toggle `B_LOOPSRC`, so multi-bar loop repetition uses `item_duplicate`.
  5. Multi-connection MCP hosts (e.g., Claude Desktop) require `REAPER_MCP_NO_SUPERSEDE=1`.
- **Planned future remedy:** Future post-RM-008 work plans to build a dedicated MUSA REAPER MCP server and minimal Lua bridge from scratch to resolve these upstream limitations directly (atomic single-block batch undo, non-blocking new project tabs, native `B_LOOPSRC` looping, and a minimal native tool surface).

See [REAPER MCP reproduction guide v1](../design/reaper-mcp-reproduction-v1.md) for complete clean-machine setup instructions.
