"""Read-only stdio MCP server exposing MUSA's verified RetrievalEngine."""
from __future__ import annotations

import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
from typing import Any

from musa.retrieval.engine import RetrievalEngine

from .service import MusaRetrievalService, build_query


def build_mcp_server(service: MusaRetrievalService):
    """Build a FastMCP server exposing read-only MUSA retrieval tools."""
    try:
        from mcp.server.fastmcp import FastMCP
        from mcp.types import ToolAnnotations
    except ImportError as exc:
        raise ImportError(
            "MCP server requires the optional 'mcp' dependency: "
            "install with `uv pip install -e '.[mcp]'` (pins mcp>=1.0.0,<2.0.0)."
        ) from exc

    mcp = FastMCP(
        'musa-retrieval',
        instructions=(
            'Read-only multimodal audio loop retrieval over MUSA FSLD bundles. '
            'Strict musical constraints are never relaxed on zero-result queries. '
            'Pass resolved_audio_path and effective_bpm from musa_retrieve into REAPER load_loops.'
        ),
    )

    read_only = ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    )

    @mcp.tool(annotations=read_only)
    def musa_catalog_status() -> dict[str, Any]:
        """Return loaded catalog scope, artifact references, candidate count, and encoder/descriptor status."""
        return service.catalog_status().model_dump(mode='json')

    @mcp.tool(annotations=read_only)
    def musa_retrieve(
        text: str | None = None,
        role: str | None = None,
        bpm_target: float | None = None,
        bpm_tolerance: float = 0.04,
        bpm_half_double: bool = False,
        key: str | None = None,
        lfer_min: float | None = None,
        lfer_max: float | None = None,
        spectral_centroid_min_hz: float | None = None,
        spectral_centroid_max_hz: float | None = None,
        rms_mean_min: float | None = None,
        rms_mean_max: float | None = None,
        top_k: int = 5,
        use_bm25: bool = True,
    ) -> dict[str, Any]:
        """Retrieve ranked audio loops matching strict musical/acoustic constraints and optional English text.

        Returns validated results with resolved_audio_path (absolute local WAV path)
        and effective_bpm (annotated before estimated), plus independent constraint diagnostics.
        Impossible requests return results=[] without relaxing constraints.
        """
        query = build_query(
            text=text,
            role=role,
            bpm_target=bpm_target,
            bpm_tolerance=bpm_tolerance,
            bpm_half_double=bpm_half_double,
            key=key,
            lfer_min=lfer_min,
            lfer_max=lfer_max,
            spectral_centroid_min_hz=spectral_centroid_min_hz,
            spectral_centroid_max_hz=spectral_centroid_max_hz,
            rms_mean_min=rms_mean_min,
            rms_mean_max=rms_mean_max,
            top_k=top_k,
        )
        return service.retrieve(query, use_bm25=use_bm25).model_dump(mode='json')

    @mcp.tool(annotations=read_only)
    def musa_compose_plan(
        plan_json: str,
        role_responses_json: str,
        selection_mode: str = 'playrate_aware',
    ) -> dict[str, Any]:
        """Deterministically schedule retrieved audio loops for an ArrangementPlan.

        Accepts a JSON ArrangementPlan and a JSON object mapping role -> McpRetrieveResponse,
        returning a validated CompositionTimeline with playrate-aware selection, bar-grid
        offsets/tiling/trimming, default role mix levels, and explicit errors without
        silently relaxing constraints.
        """
        from musa.composition import ArrangementPlan, compose_timeline
        from musa.mcp.contracts import McpRetrieveResponse

        plan = ArrangementPlan.model_validate_json(plan_json)
        raw_map = json.loads(role_responses_json)
        if not isinstance(raw_map, dict):
            raise ValueError('role_responses_json must decode to a JSON object mapping role -> response')
        role_responses = {
            str(role): McpRetrieveResponse.model_validate(payload)
            for role, payload in raw_map.items()
        }
        timeline = compose_timeline(
            plan,
            role_responses,
            selection_mode=selection_mode,  # type: ignore[arg-type]
        )
        return timeline.model_dump(mode='json')

    return mcp


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True, help='portable dense bundle directory')
    parser.add_argument('--audio-root', type=Path, required=True, help='root directory resolving relative audio paths')
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--descriptor-manifest', type=Path, help='optional acoustic descriptor manifest JSON')
    parser.add_argument('--descriptor-root', type=Path, help='optional descriptor output root directory')
    parser.add_argument('--descriptor-input-root', type=Path, help='optional descriptor samples root directory')
    parser.add_argument('--checkpoint', type=Path, help='optional pinned CLAP checkpoint for text queries')
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cpu')
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        # Keep stdout clean for MCP stdio framing during engine/model startup.
        with redirect_stdout(sys.stderr):
            encoder = None
            if args.checkpoint is not None:
                from musa.retrieval.clap import ClapEncoder

                encoder = ClapEncoder(args.checkpoint, device=args.device)
            engine = RetrievalEngine(
                args.bundle,
                args.audio_root,
                catalog=args.catalog,
                descriptor_manifest=args.descriptor_manifest,
                descriptor_root=args.descriptor_root,
                descriptor_input_root=args.descriptor_input_root,
                encoder=encoder,
            )
            if encoder is not None:
                engine.verify_encoder()
            service = MusaRetrievalService(engine)
            server = build_mcp_server(service)
        server.run(transport='stdio')
        return 0
    except (ValueError, OSError, RuntimeError, ImportError, KeyError) as exc:
        print(
            json.dumps({'error': type(exc).__name__, 'message': str(exc)}, allow_nan=False),
            file=sys.stderr,
        )
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
