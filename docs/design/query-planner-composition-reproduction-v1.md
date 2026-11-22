# Query planner and lightweight composition engine reproduction guide v1

## State

Confirmed workflow guide for [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md)
Milestone 5 ([TASK-068](../tasks/TASK-068-e2e-composition-case-study.md)). Reproduces
the end-to-end single-prompt -> LLM Query Planner (`src/musa/planner/`) -> multimodal
CLAP + BM25 hybrid retrieval (`musa-mcp`) -> Lightweight Composition Engine
(`src/musa/composition/`) -> live macOS REAPER 7.84 (`xDarkzx/Reaper-MCP` @ `525b62ca`)
arrangement and listen-and-revise workflow.

## Updated

2026-11-22.

## Related records

- Design specification: [Query planner and lightweight composition engine design v1](query-planner-composition-v1.md)
- REAPER MCP prerequisite guide: [REAPER MCP reproduction guide v1](reaper-mcp-reproduction-v1.md)
- Roadmap and tasks: [RM-009](../roadmaps/RM-009-query-planner-and-composition-engine.md),
  [TASK-064](../tasks/TASK-064-arrangement-contracts-and-design.md),
  [TASK-065](../tasks/TASK-065-llm-query-planner.md),
  [TASK-066](../tasks/TASK-066-lightweight-composition-engine.md),
  [TASK-067](../tasks/TASK-067-compose-cli-and-mcp-wiring.md),
  [TASK-068](../tasks/TASK-068-e2e-composition-case-study.md)
- Case study evidence: [2026-11-22 RM-009 E2E composition case study](../experiments/2026-11-22-query-planner-composition-case-study.md)
- Configurations: `configs/reaper_mcp/musa-reaper-profile.json`,
  `configs/reaper_mcp/mcp-client-config.template.json`,
  `configs/reaper_mcp/arrangement-prompt-v1.md`

## Prerequisites

1. Complete the base setup in [REAPER MCP reproduction guide v1](reaper-mcp-reproduction-v1.md):
   - Audited 400-loop FSLD CLAP dense bundle (`$MUSA_BUNDLE`, e.g., `data/processed/clap_proxy_v1/`) and pinned CLAP checkpoint (`data/models/clap/music_audioset_epoch_15_esc_90.14.pt`).
   - Isolated CLAP + MCP Python environment (`$MUSA_PYTHON`, Python 3.12 with `requirements/clap.lock` + `mcp>=1.0.0,<2.0.0`).
   - Pinned `xDarkzx/Reaper-MCP` (`v0.8.3` @ `525b62cab7b31f57920bd904f4c4b85627ff0aa2`) installed in its own `.venv` (`$REAPER_PYTHON`) alongside REAPER 7.84 on macOS.
2. For live LLM prompt decomposition, export OpenAI-compatible credentials in your shell (never commit keys to Git):

```sh
export MUSA_LLM_BASE_URL="https://api.openai.com/v1"   # or OpenRouter / Gemini OpenAI-compat / local vLLM / Ollama
export MUSA_LLM_API_KEY="sk-..."                        # omit or leave blank for unauthenticated local servers
export MUSA_LLM_MODEL="gpt-4o-mini"                     # any model supporting JSON chat completions
```

## 1. Offline verification (no network, no REAPER required)

Run all RM-009 contract, planner, composition engine, and CLI tests:

```sh
uv run --no-sync pytest \
  tests/test_composition_contracts.py \
  tests/test_query_planner.py \
  tests/test_composition_engine.py \
  tests/test_compose_cli_and_mcp.py \
  tests/test_reaper_arrangement.py -v
```

Run live `stdio` MCP protocol tests (including `musa_compose_plan`) in an isolated `mcp` environment:

```sh
uv run --with 'mcp>=1.0.0,<2.0.0' --with pytest --with soundfile \
  --with pydantic --with pandas --with pyarrow --with numpy --with requests \
  pytest tests/test_compose_cli_and_mcp.py tests/test_mcp_server.py -v
```

## 2. Interactive thesis demo with `musa-compose` (live LLM + CLAP + REAPER)

Run a single natural-language prompt and enter the interactive `revise>` loop (supporting natural-language track revisions, `status`, `undo [N]`, and `quit`):

```sh
PYTHONPATH="$MUSA_ROOT/src" "$MUSA_PYTHON" -m musa.composition.cli \
  --prompt "Create an 8-bar 120 BPM C-major electronic groove: 4-bar intro with punchy rhythmic drums and mellow electric keyboard chords, followed by a 4-bar main groove adding a warm deep bassline." \
  --bundle "$MUSA_ROOT/data/processed/clap_proxy_v1" \
  --audio-root "$MUSA_ROOT" \
  --catalog proxy \
  --checkpoint "$MUSA_ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --device cpu \
  --planner-backend openai \
  --selection-mode playrate_aware \
  --musa-python "$MUSA_PYTHON" \
  --reaper-python "$REAPER_PYTHON" \
  --launch-reaper-sandbox \
  --lua-bridge "$REAPER_MCP_REPO/reaper_scripts/reaper_mcp_server.lua" \
  --interactive
```

Add `--dry-run` (and omit `--reaper-python` / `--launch-reaper-sandbox`) to inspect the validated `ArrangementPlan`, CLAP+BM25 retrieval results, and `CompositionTimeline` JSON without launching REAPER.

## 3. Re-run the deterministic case study (mock planner + live CLAP + live REAPER)

To replay the recorded case study identically without live LLM API calls:

```sh
PYTHONPATH="$MUSA_ROOT/src" "$MUSA_PYTHON" scripts/run_composition_case_study.py \
  --bundle "$MUSA_ROOT/data/processed/clap_proxy_v1" \
  --audio-root "$MUSA_ROOT" \
  --catalog proxy \
  --checkpoint "$MUSA_ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --device cpu \
  --planner-backend mock \
  --selection-mode playrate_aware \
  --musa-python "$MUSA_PYTHON" \
  --reaper-python "$REAPER_PYTHON" \
  --launch-reaper-sandbox \
  --lua-bridge "$REAPER_MCP_REPO/reaper_scripts/reaper_mcp_server.lua" \
  --sandbox-dir /tmp/musa-task068-reaper-sandbox \
  --output-dir /tmp/musa-task068-repro
```

Replace `--planner-backend mock` with `--planner-backend openai` (with `MUSA_LLM_*` set) to run the same verification script with a live LLM endpoint.

## Scope and interpretation boundaries

- **Workflow feasibility vs. perceptual quality:** Passing this workflow verifies deterministic single-prompt decomposition, strict constraint preservation, playrate-aware selection, bar-grid tiling/trimming, non-destructive frozen-track revision, and impossible-constraint safety inside REAPER 7.84. It does **not** establish perceived musical quality, aesthetic cohesion, or human listening preference.
- **Deterministic planner fixture in recorded artifacts:** The recorded `TASK-068` run executed with `--planner-backend mock` because no live LLM API key was active on the workstation; the live HTTP OpenAI-compatible path is verified by unit tests (`tests/test_query_planner.py`) and uses the identical `QueryPlanner` validation/repair pipeline when `MUSA_LLM_*` variables are supplied.
- **Lightweight composition scope:** Cross-track chroma harmonic compatibility and LFER/spectral-centroid anti-masking remain out of scope for v1.
