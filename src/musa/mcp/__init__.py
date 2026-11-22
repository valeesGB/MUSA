"""Read-only Model Context Protocol (MCP) server for MUSA retrieval."""
from .arrangement import (
    bars_to_seconds,
    build_load_loops_plan,
    render_client_config,
    timeline_to_load_loops_payload,
)
from .contracts import CatalogStatus, McpRankedResult, McpRetrieveResponse, ReaperLoopEntry
from .service import MusaRetrievalService, build_query

__all__ = [
    'CatalogStatus',
    'McpRankedResult',
    'McpRetrieveResponse',
    'MusaRetrievalService',
    'ReaperLoopEntry',
    'bars_to_seconds',
    'build_load_loops_plan',
    'build_query',
    'render_client_config',
    'timeline_to_load_loops_payload',
]
