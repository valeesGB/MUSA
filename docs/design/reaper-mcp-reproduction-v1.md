# REAPER MCP reproduction guide v1

## State

Confirmed workflow guide for [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md)
Milestone 4 ([TASK-062](../tasks/TASK-062-reaper-case-study.md)). Reproduces the
verified two-server `stdio` MCP setup (`musa-mcp` + `xDarkzx/Reaper-MCP`
`v0.8.3` @ `525b62ca`) on macOS with REAPER 7.84.

## Updated

2026-11-22.

## Related records

- Design contract: [REAPER MCP integration design v1](reaper-mcp-integration-v1.md)
- Roadmap and tasks: [RM-008](../roadmaps/RM-008-reaper-mcp-integration.md),
  [TASK-059](../tasks/TASK-059-reaper-mcp-audit.md),
  [TASK-060](../tasks/TASK-060-musa-retrieval-mcp.md),
  [TASK-061](../tasks/TASK-061-reaper-mcp-integration.md),
  [TASK-062](../tasks/TASK-062-reaper-case-study.md)
- Verified runs: [2026-11-21 REAPER MCP audit](../experiments/2026-11-21-reaper-mcp-audit.md),
  [2026-11-21 MUSA retrieval MCP verification](../experiments/2026-11-21-musa-retrieval-mcp.md),
  [2026-11-21 Dual-MCP REAPER integration verification](../experiments/2026-11-21-reaper-mcp-integration.md),
  [2026-11-21 REAPER qualitative case study](../experiments/2026-11-21-reaper-case-study.md)
- Configurations: `configs/reaper_mcp/musa-reaper-profile.json`,
  `configs/reaper_mcp/mcp-client-config.template.json`,
  `configs/reaper_mcp/arrangement-prompt-v1.md`

## Pinned components

- **MUSA repository:** Python >= 3.11 (verified on CPython `3.13.9` and `3.12.12`) managed via `uv`, optional extra `.[dev,audio,mcp]` (`mcp>=1.0.0,<2.0.0`; locked at `mcp==1.30.0`).
- **Upstream REAPER MCP:** `https://github.com/xDarkzx/Reaper-MCP` pinned at `v0.8.3` commit `525b62cab7b31f57920bd904f4c4b85627ff0aa2` (Apache-2.0).
- **REAPER DAW:** REAPER `7.84` on macOS Apple Silicon (`arm64`), running `reaper_scripts/reaper_mcp_server.lua` natively via ReaScript (no `reapy`, no `libpython` dylib setup).

## Step-by-step setup on a clean local workstation

### 1. Prepare MUSA's MCP environment

From the MUSA repository root (`$MUSA_ROOT`):

```sh
export MUSA_ROOT="$(pwd)"
uv venv --python 3.12 .venv-mcp
UV_PROJECT_ENVIRONMENT=.venv-mcp uv sync --frozen --extra dev --extra audio --extra mcp
```

Ensure an audited FSLD portable retrieval bundle exists (built via [Retrieval reproduction guide](retrieval-reproduction-v1.md)) and export its directory as `$MUSA_BUNDLE`. If running semantic text queries, also download the pinned CLAP checkpoint and use `.venv-clap` plus `mcp>=1.0.0,<2.0.0`.

### 2. Install the pinned upstream REAPER MCP server in an isolated environment

```sh
mkdir -p "$HOME/tools"
git clone https://github.com/xDarkzx/Reaper-MCP.git "$HOME/tools/Reaper-MCP"
git -C "$HOME/tools/Reaper-MCP" checkout 525b62cab7b31f57920bd904f4c4b85627ff0aa2

uv venv --python 3.12 "$HOME/tools/Reaper-MCP/.venv"
uv pip install --python "$HOME/tools/Reaper-MCP/.venv/bin/python" "$HOME/tools/Reaper-MCP"
```

### 3. Load and start the Lua bridge inside REAPER

1. Open REAPER.
2. Open **Actions → Show action list… → New action… → Load ReaScript…**
3. Select `$HOME/tools/Reaper-MCP/reaper_scripts/reaper_mcp_server.lua` and click **Run**.
4. Confirm the script runs continuously in the background (it watches `$TMPDIR/reaper_mcp` on macOS, matching Python's `tempfile.gettempdir()`).

### 4. Render the portable dual-server MCP client config

Render `configs/reaper_mcp/mcp-client-config.template.json` with your local paths (never commit rendered personal paths back to Git):

```sh
.venv-mcp/bin/python - <<'PY'
import json, os
from pathlib import Path
from musa.mcp import render_client_config

root = Path(os.environ['MUSA_ROOT']).resolve()
reaper_repo = Path.home() / 'tools' / 'Reaper-MCP'
cfg = render_client_config(
    root / 'configs/reaper_mcp/mcp-client-config.template.json',
    {
        'MUSA_MCP_PYTHON': str(root / '.venv-mcp/bin/python'),
        'MUSA_BUNDLE': os.environ['MUSA_BUNDLE'],
        'MUSA_AUDIO_ROOT': str(root),
        'MUSA_CATALOG': 'proxy',
        'MUSA_ROOT': str(root),
        'REAPER_MCP_PYTHON': str(reaper_repo / '.venv/bin/python'),
    },
)
print(json.dumps(cfg, indent=2))
PY
```

Copy the JSON into your MCP client configuration (e.g., Claude Desktop or Cursor) and supply `configs/reaper_mcp/arrangement-prompt-v1.md` as the arrangement workflow instructions. If using semantic text queries, append `["--checkpoint", "/path/to/music_audioset_epoch_15_esc_90.14.pt"]` to the `musa-retrieval` `args`.

### 5. Re-run automated verification and case study

Run offline unit and stdio protocol tests (no REAPER required):

```sh
.venv-mcp/bin/pytest tests/test_mcp_server.py tests/test_reaper_arrangement.py -v
```

Run the live end-to-end verification and qualitative case study against a sandboxed macOS REAPER instance (leaves personal REAPER preferences untouched):

```sh
PYTHONPATH="$MUSA_ROOT/src" .venv-mcp/bin/python scripts/verify_reaper_mcp_e2e.py \
  --bundle "$MUSA_BUNDLE" \
  --audio-root "$MUSA_ROOT" \
  --catalog proxy \
  --musa-python "$MUSA_ROOT/.venv-mcp/bin/python" \
  --reaper-python "$HOME/tools/Reaper-MCP/.venv/bin/python" \
  --project-bpm 120.0 \
  --launch-reaper-sandbox \
  --lua-bridge "$HOME/tools/Reaper-MCP/reaper_scripts/reaper_mcp_server.lua"

PYTHONPATH="$MUSA_ROOT/src" .venv-mcp/bin/python scripts/run_reaper_case_study.py \
  --bundle "$MUSA_BUNDLE" \
  --audio-root "$MUSA_ROOT" \
  --catalog proxy \
  --checkpoint "$MUSA_ROOT/data/models/clap/music_audioset_epoch_15_esc_90.14.pt" \
  --device cpu \
  --musa-python "$MUSA_ROOT/.venv-mcp/bin/python" \
  --reaper-python "$HOME/tools/Reaper-MCP/.venv/bin/python" \
  --project-bpm 120.0 \
  --launch-reaper-sandbox \
  --lua-bridge "$HOME/tools/Reaper-MCP/reaper_scripts/reaper_mcp_server.lua" \
  --output-dir /tmp/musa-reaper-case-study-repro
```

*(Omit `--checkpoint` when running constraint-only retrieval without CLAP weights.)*

## Observed upstream quirks, limits, and future direction

- **Module entry point:** `xDarkzx/Reaper-MCP` must be invoked as `python -m reaper_mcp.main` (not `python -m reaper_mcp`, as the package has no `__main__.py`).
- **Multi-connection clients:** Keep `REAPER_MCP_NO_SUPERSEDE=1` set in the MCP client environment so multi-connection hosts (such as Claude Desktop) do not trigger self-retirement of the first server process.
- **No non-blocking `project_new`:** `project_new` is deliberately excluded from the frozen 18-tool `musa-v1` allowlist because upstream invokes REAPER action `40023`, which opens a blocking modal save prompt on unsaved projects; open a fresh project/tab manually in REAPER before starting a new arrangement.
- **Multi-step undo granularity:** `load_loops` executes separate Lua commands per track and item; undoing a full 3-track placement requires `project_undo(steps=6)` rather than `steps=1`.
- **Loop repetition:** `item_insert_media` does not toggle `B_LOOPSRC`; extend shorter loops across multiple bars via `item_duplicate(item_index, count, spacing_sec=0.0)`.
- **Scope boundary:** Completing this workflow demonstrates editable multitrack DAW orchestration from retrieved audio loops and does **not** establish perceived musical quality, aesthetic coherence, or human-listening validation.
- **Future direction (custom MCP from scratch):** To remedy these upstream limitations (atomic single-step batch undo, non-blocking new project tabs, native `B_LOOPSRC` loop extension, and a minimal native toolset without third-party profile/supersede workarounds), future work beyond RM-008 plans to replace the upstream REAPER MCP server with a custom MUSA REAPER MCP server and Lua bridge built from scratch. See [REAPER MCP integration design v1](reaper-mcp-integration-v1.md#planned-future-work-custom-musa-reaper-mcp-server-from-scratch).
- **Future integration (LLM prompt decomposition -> `TASK-061`):** When MUSA implements the LLM layer that divides a single natural-language user prompt into per-role queries and bar layout, it must connect directly into `TASK-061`'s `musa_retrieve` -> `src/musa/mcp/arrangement.py` (`build_load_loops_plan`) -> REAPER `load_loops` handoff and keep `configs/reaper_mcp/arrangement-prompt-v1.md` synchronized. See [REAPER MCP integration design v1](reaper-mcp-integration-v1.md#planned-future-integration-llm-prompt-decomposition-layer---task-061-arrangement-handoff).
