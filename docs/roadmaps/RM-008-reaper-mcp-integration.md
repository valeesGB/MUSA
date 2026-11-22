# RM-008 · REAPER DAW integration via MCP

| Field | Value |
| --- | --- |
| ID | RM-008 |
| Status | completed |
| Created | 2026-11-20 |
| Updated | 2026-11-22 |
| Supersedes | none |
| Replaced by | none |

## Trade-offs: Existing REAPER MCP vs. Building a Custom Server

Before writing DAW integration code, MUSA must choose between reusing an existing open-source REAPER MCP server or building a custom MUSA-specific REAPER MCP server.

| Dimension | Option A: Reuse an existing REAPER MCP *(Proposed Default)* | Option B: Build a custom MUSA REAPER MCP *(Fallback)* |
| --- | --- | --- |
| **Engineering effort & thesis scope** | **Low (days).** Avoids authoring and maintaining a Lua IPC daemon and ReaScript wrapper from scratch, keeping thesis effort focused on MUSA's core contribution (multimodal retrieval and acoustic constraints). | **High (1–2+ weeks).** Requires designing, debugging, and documenting both a Python MCP server and a persistent REAPER Lua IPC bridge. |
| **MCP composability** | **High.** Demonstrates MCP's intended pattern: composing a domain-specific retrieval server (`musa`) with an off-the-shelf DAW server. | **Medium.** Couples MUSA to custom DAW plumbing, though it produces a tightly scoped single-purpose artifact. |
| **macOS / Apple Silicon reliability** | **Good if Lua-bridge-based** (e.g., `shiehn/total-reaper-mcp`, `shvaykovski/reaper-daw-mcp-server`, `TwelveTake-Studios/reaper-mcp`). Excludes `reapy`-based servers (brittle `libpython` dylib linking on macOS) and OSC-only servers (cannot reliably insert local WAV files or configure item loop/playrate properties). | **High.** Direct control over native Lua ReaScript calls (`AddMediaItemToTrack`, `PCM_Source_CreateFromFile`, `D_PLAYRATE`, `B_LOOPSRC`, `Undo_BeginBlock`) with no third-party bridge dependency. |
| **LLM tool accuracy & context overhead** | **Medium (main risk).** Broad community servers expose 50–500+ low-level ReaScript tools, increasing token cost and risking stateful `InsertMedia` cursor/track-selection bugs unless tool filtering or explicit prompts are enforced. | **High.** Exposes only ~8–10 high-level, Pydantic-validated arrangement primitives (such as `place_audio_loop` with built-in BPM playrate calculation and undo blocks). |
| **Reproducibility & offline testability** | **Medium.** Requires pinning the upstream repository to an exact commit SHA/tag and auditing it; DAW actions require live REAPER checks, while MUSA's retrieval wrapper remains fully offline-testable in `pytest`. | **High.** Full unit-test coverage over schemas, bridge payloads, and optional deterministic `.rpp` export verification. |

**Proposed strategy:** Start with **Option A** — audit and pin an existing Python + Lua-bridge REAPER MCP server in [TASK-059](../tasks/TASK-059-reaper-mcp-audit.md), paired with a thin read-only MUSA retrieval MCP wrapper in [TASK-060](../tasks/TASK-060-musa-retrieval-mcp.md). Keep an explicit **fallback gate in `TASK-059`**: pivot to a minimal custom Lua bridge (Option B) only if no audited open-source server reliably inserts local WAV files onto named target tracks at requested bar positions with BPM/playrate alignment and undo blocks on macOS REAPER.

## Goal and completion criteria

Connect MUSA's verified hybrid retrieval engine ([RM-001](RM-001-multimodal-retrieval.md)) to a live REAPER DAW timeline through the Model Context Protocol (MCP), enabling editable multitrack loop placement and iterative track revision from structured retrieval results.

Complete the roadmap when all four milestones have verified acceptance evidence: a frozen integration design, an offline-tested MUSA retrieval MCP wrapper, live macOS REAPER placement and error-handling verification, and a reproducible qualitative thesis case study with explicit limitations.

## Scope and requirements

- **Confirmed requirements:** Reuse MUSA's frozen retrieval contracts (`Query`, `Response`, `RetrievalEngine`) without altering `RM-001`, `RM-005`, or `RM-006` semantics or artifacts; manage Python dependencies with `uv`; keep optional MCP dependencies isolated from existing frozen audio/CLAP environments; keep planning separate from implementation adoption.
- **Outside scope:** Modifying frozen retrieval models or benchmark artifacts; automated mixing/mastering optimization; LLM comparison benchmarks; perceptual musical-quality or human-listening claims.

## Assumptions, proposed defaults, and open questions

- **Assumptions:** Local macOS workstation has REAPER installed and can run persistent Lua ReaScripts; existing FSLD proxy/full portable bundles remain available locally outside Git.
- **Proposed defaults:** Python + Lua-bridge upstream REAPER MCP (candidate shortlist: `shiehn/total-reaper-mcp`, `shvaykovski/reaper-daw-mcp-server`, `TwelveTake-Studios/reaper-mcp`), paired with a read-only `stdio` Python MCP wrapper (`FastMCP` / official `mcp` SDK) around `musa.retrieval.RetrievalEngine`. No server or SDK version is adopted until `TASK-059` freezes `docs/design/reaper-mcp-integration-v1.md`.
- **Open questions:** Which audited upstream REAPER MCP server passes targeted WAV insertion and BPM/playrate (`D_PLAYRATE`) checks cleanly on macOS REAPER without `InsertMedia` track-selection bugs? Which MCP client will be used for the qualitative case study in `TASK-062`?

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | Selection and design | Audit Lua-bridge REAPER MCP candidates on macOS, exclude `reapy`/OSC-only, and freeze design + interface contract | Pinned upstream server (or custom-bridge fallback spec) and `docs/design/reaper-mcp-integration-v1.md` verified | [TASK-059](../tasks/TASK-059-reaper-mcp-audit.md) |
| 2 | MUSA retrieval MCP | Implement read-only `stdio` MCP wrapper around `RetrievalEngine` preserving strict contracts and diagnostics | Offline `pytest` unit and MCP-protocol tests pass without REAPER; existing suite stays green | [TASK-060](../tasks/TASK-060-musa-retrieval-mcp.md) |
| 3 | End-to-end integration | Wire client config and arrangement workflow; verify live macOS REAPER placement, BPM alignment, undo, and failure modes | Multi-track placement, BPM/playrate alignment, undo reversal, and error handling verified on live REAPER | [TASK-061](../tasks/TASK-061-reaper-mcp-integration.md) |
| 4 | Qualitative case study and guide | Run 1–2 prompt-to-REAPER case studies with track revision and publish reproducible setup guide | Dated record in `docs/experiments/` captures pinned versions, retrieval responses, REAPER artifacts, and explicit limits | [TASK-062](../tasks/TASK-062-reaper-case-study.md) |

## Interfaces and behavior

- **MUSA retrieval MCP (`TASK-060`):** Read-only `stdio` MCP server accepting structured `Query` inputs (text, role, BPM target/tolerance, key, acoustic bounds, `top_k`) and returning validated `Response` payloads with resolved local WAV paths, tempo/key/role metadata, scores, and constraint diagnostics. Never silently relaxes constraints on zero-result queries.
- **REAPER DAW MCP (`TASK-059` / `TASK-061`):** Executes project tempo setup, role-named track creation, local WAV media-item placement at target bar/beat positions, loop and playrate configuration, undo blocks, and session readback over REAPER's Lua ReaScript bridge. Missing files, empty retrieval responses, or a disconnected bridge must fail explicitly without corrupting the open REAPER project.

## Validation strategy

- **Offline software verification (`TASK-060`):** Automated `pytest` coverage of MCP tool schemas, strict constraint enforcement, impossible-query diagnostics, and error paths using fixture bundles without REAPER running.
- **Live DAW verification (`TASK-061`):** Bounded live macOS REAPER test script/checklist verifying track creation, WAV insertion, playrate calculation, undo reversal, and disconnected-bridge failures via REAPER session readback.
- **Qualitative workflow demonstration (`TASK-062`):** Dated experiment record with pinned commits, saved retrieval JSON outputs, `.rpp` snapshots or screenshots, and explicit statement that workflow completion does not validate perceived musical quality.

## Related memory

- Confirmed scope: [Project context](../context.md)
- Decisions: [Decisions by topic](../decisions.md)
- Status: [Current status](../status.md)
- Retrieval engine API: [Engine and CLI design](../design/engine-cli-v1.md) and [RM-001](RM-001-multimodal-retrieval.md)
- GitHub tracker: [Issue #126](https://github.com/valeesGB/MUSA/issues/126); open sibling roadmap reserving `TASK-056`–`TASK-058`: [RM-007 Issue #116](https://github.com/valeesGB/MUSA/issues/116)

## Progress and next action

- Evidence: All four milestones (M1–M4) complete with verified evidence:
  - M1 ([TASK-059](../tasks/TASK-059-reaper-mcp-audit.md)): [audit record](../experiments/2026-11-21-reaper-mcp-audit.md) & [integration design v1](../design/reaper-mcp-integration-v1.md) (18-tool `musa-v1` allowlist; [PR #133](https://github.com/valeesGB/MUSA/pull/133)).
  - M2 ([TASK-060](../tasks/TASK-060-musa-retrieval-mcp.md)): `src/musa/mcp/` & [MCP verification](../experiments/2026-11-21-musa-retrieval-mcp.md) ([PR #136](https://github.com/valeesGB/MUSA/pull/136)).
  - M3 ([TASK-061](../tasks/TASK-061-reaper-mcp-integration.md)): `configs/reaper_mcp/` & [integration verification](../experiments/2026-11-21-reaper-mcp-integration.md) ([PR #137](https://github.com/valeesGB/MUSA/pull/137)).
  - M4 ([TASK-062](../tasks/TASK-062-reaper-case-study.md)): [case study record](../experiments/2026-11-21-reaper-case-study.md) & [reproduction guide v1](../design/reaper-mcp-reproduction-v1.md) ([PR #138](https://github.com/valeesGB/MUSA/pull/138)).
- Blockers: None.
- Next action: Review and merge remaining RM-008 pull requests into `main` when ready. Future follow-on work beyond RM-008 plans (1) linking MUSA's upcoming LLM prompt-decomposition component directly into [TASK-061](../tasks/TASK-061-reaper-mcp-integration.md)'s `musa_retrieve` -> `build_load_loops_plan` handoff, and (2) building a dedicated MUSA REAPER MCP server from scratch; both are recorded in [integration design v1](../design/reaper-mcp-integration-v1.md).

## Change history

- 2026-11-20: Created draft roadmap with upfront existing-vs-custom REAPER MCP trade-off analysis and decomposed into `TASK-059`–`TASK-062` ([Tracker #126](https://github.com/valeesGB/MUSA/issues/126)).
- 2026-11-21: Completed Milestone 1 (`TASK-059`); froze `xDarkzx/Reaper-MCP` (`525b62ca`) + `musa-v1` profile and MUSA–REAPER interface contract in `docs/design/reaper-mcp-integration-v1.md`.
- 2026-11-21: Completed Milestone 2 (`TASK-060`); implemented read-only `musa-mcp` stdio server (`src/musa/mcp/`) with offline unit and MCP protocol tests.
- 2026-11-21: Completed Milestone 3 (`TASK-061`); added portable dual-MCP configs, arrangement planner, and live macOS REAPER 7.84 multi-track/undo/failure verification.
- 2026-11-21: Completed Milestone 4 (`TASK-062`) and marked RM-008 completed; executed live 3-track case study with bass revision swap and published reproduction guide.
- 2026-11-22: Merged planning [PR #131](https://github.com/valeesGB/MUSA/pull/131) into `main`, tightened `musa-v1` allowlist from 22 to 18 tools (verified `18 / 18` registration on `525b62ca`; dropped `project_new`, `project_undo_group`, `item_insert_media`, and `track_create`), documented planned future work to build a custom MUSA REAPER MCP server from scratch, and added the integration memo linking the upcoming LLM prompt-decomposition component into `TASK-061`.
