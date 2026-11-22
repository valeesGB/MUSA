# 2026-11-21 · Qualitative MUSA + REAPER MCP case study (v1)

## State

Recorded qualitative workflow demonstration for
[TASK-062](../tasks/TASK-062-reaper-case-study.md) (RM-008 Milestone 4).
Captures an end-to-end multitrack retrieval, REAPER 7.84 timeline placement,
and listen-and-revise bass track swap with saved JSON receipts and `.rpp`
project snapshots. Establishes **workflow feasibility only**; makes no claim
about perceived musical quality, stylistic relevance, or human evaluation.

## Environment and pinned revisions

- **Date:** 2026-11-21
- **Branch base:** `issue-129-reaper-mcp-integration` (`135415b`)
- **Host OS / Arch:** macOS (Apple Silicon `arm64`)
- **DAW:** REAPER `7.84` (`/Applications/REAPER.app/Contents/MacOS/REAPER`),
  isolated `-cfgfile` sandbox
- **MUSA MCP server:** `musa.mcp.server` (`CPython 3.13.9`, `mcp==1.30.0`, `uv.lock`)
- **REAPER MCP server:** `xDarkzx/Reaper-MCP` `v0.8.3`
  (`525b62cab7b31f57920bd904f4c4b85627ff0aa2`, Apache-2.0), restricted to the
  `musa-v1` allowlist profile (`configs/reaper_mcp/musa-reaper-profile.json`;
  initial run executed with 22 allowlisted tools and subsequently tightened to
  18 tools on 2026-11-22 without altering any tool used in this case study)
- **Audio source:** Real FSLD proxy WAV files under `data/raw/fsld/proxy/audio/`
  (16-loop audited constraint-only bundle built locally outside Git)

## Command executed

```sh
PYTHONPATH=/tmp/musa-task060-wt/src /tmp/musa-rm008-venv/bin/python \
  scripts/run_reaper_case_study.py \
  --bundle /tmp/musa-rm008-live/fsld-bundle \
  --audio-root /Users/valeriolisita/Projects/bsc-thesis \
  --catalog proxy \
  --musa-python /tmp/musa-rm008-venv/bin/python \
  --reaper-python /tmp/musa-rm008-live/venv-reaper/bin/python \
  --project-bpm 120.0 \
  --launch-reaper-sandbox \
  --lua-bridge /tmp/musa-rm008-live/xdarkzx-reaper-mcp/reaper_scripts/reaper_mcp_server.lua \
  --sandbox-dir /tmp/musa-rm008-live/reaper-sandbox-case-study \
  --output-dir docs/experiments/artifacts/reaper-case-study-v1
```

## Case study walkthrough: 120 BPM C-major 3-track groove + bass swap

1. **Retrieval (`musa_retrieve` over MCP `stdio`):**
   - `drums` (`role="drums", bpm_target=125.0, bpm_tolerance=0.02, top_k=3`) → rank 1: `fsld:5163` (`5163.wav`, annotated `125.0 BPM`).
   - `bass` (`role="bass", bpm_target=120.0, bpm_tolerance=0.04, key="C", top_k=3`) → rank 1: `fsld:11116` (`11116.wav`, `120.0 BPM`, key `C`); rank 2: `fsld:39451` (`39451.wav`, `120.0 BPM`, key `C`).
   - `keys` (`role="keys", bpm_target=120.0, bpm_tolerance=0.04, key="C", top_k=3`) → rank 1: `fsld:11526` (`11526.wav`, `120.0 BPM`, key `C`).
2. **Initial multitrack arrangement (`session_v1_initial.rpp`, bridge connected in `3.64 s`):**
   - `load_loops(project_bpm=120.0, match_tempo=True)` created tracks `drums`, `bass`, and `keys` and inserted all three WAVs with zero errors. `fsld:5163` (`125.0 BPM`) was automatically pitch-preserved time-stretched to **`playrate = 0.96`** (`length = 2.0 s`).
   - `item_duplicate(item_index=0, count=1, spacing_sec=0.0)` extended the 1-bar drum loop to 2 bars (`0.0 s` and `2.0 s`).
   - `track_set_volume(track_index=1, volume_db=-3.0)` trimmed the `bass` track level to `-3.0 dB`.
3. **Listen-and-revise bass swap (`session_v2_revised.rpp`):**
   - Inspected `bass` track (`item_get_all(track_index=1)`), deleted rank-1 `fsld:11116` via `item_delete`, and inserted rank-2 `fsld:39451` (`39451.wav`, `120.0 BPM`, key `C`, exact `8.0 s` = 4 bars) via `load_loops`.
   - REAPER readback confirmed `"bass"` track reuse (`tracks_reused: ["bass"]`), preserved `-3.0 dB` track mix (`volume_db: -3`), and untouched `drums` and `keys` items.

### Timeline readback summary (before vs. after revision)

| Stage | Track 0 (`drums`, `0.0 dB`) | Track 1 (`bass`, `-3.0 dB`) | Track 2 (`keys`, `0.0 dB`) | Saved `.rpp` |
| --- | --- | --- | --- | --- |
| **v1 (initial)** | `5163.wav` @ `0.0 s` & `2.0 s` (`len=2.0 s`, `rate=0.96`) | `11116.wav` @ `0.0 s` (`len=23.777 s`, `rate=1.0`) | `11526.wav` @ `0.0 s` (`len=3.997 s`, `rate=1.0`) | [session_v1_initial.rpp](artifacts/reaper-case-study-v1/session_v1_initial.rpp) |
| **v2 (revised)** | Unchanged (`5163.wav` ×2, `rate=0.96`) | **`39451.wav` @ `0.0 s` (`len=8.0 s`, `rate=1.0`)** | Unchanged (`11526.wav`, `rate=1.0`) | [session_v2_revised.rpp](artifacts/reaper-case-study-v1/session_v2_revised.rpp) |

## Saved artifacts (sanitized text only; no raw audio in Git)

- [retrieval_responses.json](artifacts/reaper-case-study-v1/retrieval_responses.json) — exact `musa_catalog_status` and `musa_retrieve` outputs for all three roles.
- [session_v1_readback.json](artifacts/reaper-case-study-v1/session_v1_readback.json) — REAPER 7.84 `project_get_info`, `track_get_all`, `item_get_all`, and tool receipts for v1.
- [session_v2_readback.json](artifacts/reaper-case-study-v1/session_v2_readback.json) — REAPER 7.84 readback and revision receipts after swapping `bass` from `fsld:11116` to `fsld:39451`.
- [session_v1_initial.rpp](artifacts/reaper-case-study-v1/session_v1_initial.rpp) and [session_v2_revised.rpp](artifacts/reaper-case-study-v1/session_v2_revised.rpp) — real REAPER 7.84 project files (`<MUSA_ROOT>` placeholder substituted for portability).

## Limitations, upstream quirks, and future direction

- **No perceptual musical-quality claim:** This demonstration verifies editable multitrack retrieval, tempo stretching, and non-destructive track revision in REAPER. Musical compatibility, groove cohesion, and subjective quality remain unassessed and require human listening.
- **Constraint-only local retrieval:** This workstation has no local CLAP `.pt` checkpoint, so the live run used structured catalog constraints (`role`, `bpm`, `key`) over 16 real FSLD proxy WAVs; semantic hybrid queries use the identical MCP handoff when `--checkpoint` is provided.
- **Upstream REAPER MCP quirks observed across RM-008:**
  1. `xDarkzx/Reaper-MCP` requires `-m reaper_mcp.main` rather than `-m reaper_mcp`.
  2. `project_new` calls REAPER action `40023`, which blocks the Lua bridge with a modal save dialog on dirty sessions (removed in the tightened 18-tool allowlist).
  3. Multi-track `load_loops` batches emit separate REAPER undo steps (`project_undo(steps=N)` needed for full batch rollback).
  4. `item_insert_media` does not toggle `B_LOOPSRC`, so multi-bar loop repetition uses `item_duplicate`.
  5. Multi-connection MCP hosts (e.g., Claude Desktop) require `REAPER_MCP_NO_SUPERSEDE=1`.
- **Planned future remedy:** Future post-RM-008 work plans to build a dedicated MUSA REAPER MCP server and minimal Lua bridge from scratch to resolve these upstream limitations directly (atomic single-block batch undo, non-blocking new project tabs, native `B_LOOPSRC` looping, and a minimal native tool surface).

See [REAPER MCP reproduction guide v1](../design/reaper-mcp-reproduction-v1.md) for complete clean-machine setup instructions.
