"""Dual-MCP and offline dry-run orchestrator for MUSA Query Planner + Composition Engine."""
from __future__ import annotations

import asyncio
from collections.abc import Mapping
from dataclasses import dataclass
import json
import math
from pathlib import Path
import tempfile
import time
from typing import Any

from musa.mcp.arrangement import timeline_to_load_loops_payload
from musa.mcp.contracts import CatalogStatus, McpRetrieveResponse
from musa.mcp.service import MusaRetrievalService
from musa.planner.service import PlannerResult, QueryPlanner
from musa.retrieval.contracts.models import Query, Role

from .contracts import ArrangementPlan, ClipPlacementOp, CompositionTimeline, SelectionMode
from .engine import compose_timeline


def parse_mcp_tool_json(call_result: Any) -> dict[str, Any]:
    """Parse JSON content from an MCP CallToolResult."""
    text = call_result.content[0].text
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return {'raw_text': text, 'isError': bool(call_result.isError)}
    if isinstance(parsed, dict):
        return parsed
    return {'value': parsed}


def clean_reaper_ipc_dir() -> None:
    """Remove stale file-IPC messages before launching a fresh REAPER sandbox."""
    ipc = Path(tempfile.gettempdir()) / 'reaper_mcp'
    if ipc.exists():
        for item in ipc.iterdir():
            if item.is_file():
                try:
                    item.unlink()
                except OSError:
                    pass


def query_to_mcp_args(query: Query, *, use_bm25: bool = True) -> dict[str, Any]:
    """Convert a validated MUSA Query into flat musa_retrieve MCP tool arguments."""
    args: dict[str, Any] = {'top_k': query.top_k, 'use_bm25': use_bm25}
    if query.text is not None:
        args['text'] = query.text
    if query.role is not None:
        args['role'] = query.role
    if query.bpm is not None:
        args['bpm_target'] = query.bpm.target
        args['bpm_tolerance'] = query.bpm.tolerance
        args['bpm_half_double'] = query.bpm.half_double
    if query.key is not None:
        args['key'] = query.key
    if query.lfer is not None:
        if query.lfer.lower is not None:
            args['lfer_min'] = query.lfer.lower
        if query.lfer.upper is not None:
            args['lfer_max'] = query.lfer.upper
    if query.spectral_centroid_hz is not None:
        if query.spectral_centroid_hz.lower is not None:
            args['spectral_centroid_min_hz'] = query.spectral_centroid_hz.lower
        if query.spectral_centroid_hz.upper is not None:
            args['spectral_centroid_max_hz'] = query.spectral_centroid_hz.upper
    if query.rms_mean is not None:
        if query.rms_mean.lower is not None:
            args['rms_mean_min'] = query.rms_mean.lower
        if query.rms_mean.upper is not None:
            args['rms_mean_max'] = query.rms_mean.upper
    return args


@dataclass
class CompositionSessionState:
    """Mutable session state carried across initial planning and listen-and-revise turns."""

    catalog_status: CatalogStatus
    planner_result: PlannerResult
    plan: ArrangementPlan
    retrieval_responses: dict[str, McpRetrieveResponse]
    timeline: CompositionTimeline

    def to_receipt(self) -> dict[str, Any]:
        return {
            'catalog_status': self.catalog_status.model_dump(mode='json'),
            'planner': {
                'backend': self.planner_result.backend,
                'model': self.planner_result.model,
                'attempts': self.planner_result.attempts,
                'warnings': list(self.planner_result.warnings),
            },
            'plan': self.plan.model_dump(mode='json'),
            'retrieval_responses': {
                role: resp.model_dump(mode='json')
                for role, resp in self.retrieval_responses.items()
            },
            'timeline': self.timeline.model_dump(mode='json'),
        }


class CompositionOrchestrator:
    """Coordinates QueryPlanner, MUSA retrieval, CompositionEngine, and REAPER MCP."""

    def __init__(
        self,
        planner: QueryPlanner,
        *,
        selection_mode: SelectionMode = 'playrate_aware',
        use_bm25: bool = True,
        default_top_k: int = 5,
    ) -> None:
        self.planner = planner
        self.selection_mode = selection_mode
        self.use_bm25 = use_bm25
        self.default_top_k = default_top_k

    def plan_and_retrieve_local(
        self,
        user_prompt: str,
        service: MusaRetrievalService,
        *,
        rank_overrides: Mapping[str, int] | None = None,
    ) -> CompositionSessionState:
        """Execute planning, retrieval, and timeline composition offline against a local service."""
        status = service.catalog_status()
        planner_res = self.planner.plan(
            user_prompt,
            catalog_status=status,
            default_top_k=self.default_top_k,
        )
        responses: dict[str, McpRetrieveResponse] = {}
        for track in planner_res.plan.tracks:
            responses[track.role] = service.retrieve(
                track.resolved_query(),
                use_bm25=self.use_bm25,
            )
        timeline = compose_timeline(
            planner_res.plan,
            responses,
            selection_mode=self.selection_mode,
            rank_overrides=rank_overrides,
        )
        return CompositionSessionState(
            catalog_status=status,
            planner_result=planner_res,
            plan=planner_res.plan,
            retrieval_responses=responses,
            timeline=timeline,
        )

    def revise_and_retrieve_local(
        self,
        state: CompositionSessionState,
        revision_prompt: str,
        service: MusaRetrievalService,
        *,
        session_readback: dict[str, Any] | None = None,
        rank_overrides: Mapping[str, int] | None = None,
    ) -> CompositionSessionState:
        """Revise an arrangement offline, reusing cached hits for frozen=True tracks."""
        planner_res = self.planner.revise(
            state.plan,
            revision_prompt,
            session_readback=session_readback,
            catalog_status=state.catalog_status,
            default_top_k=self.default_top_k,
        )
        responses: dict[str, McpRetrieveResponse] = {}
        for track in planner_res.plan.tracks:
            if track.frozen and track.role in state.retrieval_responses:
                responses[track.role] = state.retrieval_responses[track.role]
            else:
                responses[track.role] = service.retrieve(
                    track.resolved_query(),
                    use_bm25=self.use_bm25,
                )
        timeline = compose_timeline(
            planner_res.plan,
            responses,
            selection_mode=self.selection_mode,
            rank_overrides=rank_overrides,
        )
        return CompositionSessionState(
            catalog_status=state.catalog_status,
            planner_result=planner_res,
            plan=planner_res.plan,
            retrieval_responses=responses,
            timeline=timeline,
        )

    async def plan_and_retrieve_mcp(
        self,
        user_prompt: str,
        musa_session: Any,
        *,
        rank_overrides: Mapping[str, int] | None = None,
    ) -> CompositionSessionState:
        """Execute planning, retrieval over musa-mcp stdio, and timeline composition."""
        status_raw = await musa_session.call_tool('musa_catalog_status', {})
        if status_raw.isError:
            raise RuntimeError(f'musa_catalog_status failed: {status_raw.content}')
        status = CatalogStatus.model_validate_json(status_raw.content[0].text)

        planner_res = self.planner.plan(
            user_prompt,
            catalog_status=status,
            default_top_k=self.default_top_k,
        )
        responses: dict[str, McpRetrieveResponse] = {}
        for track in planner_res.plan.tracks:
            qargs = query_to_mcp_args(track.resolved_query(), use_bm25=self.use_bm25)
            res = await musa_session.call_tool('musa_retrieve', qargs)
            if res.isError:
                raise RuntimeError(f'musa_retrieve failed for {track.role}: {res.content}')
            responses[track.role] = McpRetrieveResponse.model_validate_json(res.content[0].text)

        timeline = compose_timeline(
            planner_res.plan,
            responses,
            selection_mode=self.selection_mode,
            rank_overrides=rank_overrides,
        )
        return CompositionSessionState(
            catalog_status=status,
            planner_result=planner_res,
            plan=planner_res.plan,
            retrieval_responses=responses,
            timeline=timeline,
        )

    async def revise_and_retrieve_mcp(
        self,
        state: CompositionSessionState,
        revision_prompt: str,
        musa_session: Any,
        *,
        session_readback: dict[str, Any] | None = None,
        rank_overrides: Mapping[str, int] | None = None,
    ) -> CompositionSessionState:
        """Revise an arrangement via musa-mcp stdio, reusing cached hits for frozen tracks."""
        planner_res = self.planner.revise(
            state.plan,
            revision_prompt,
            session_readback=session_readback,
            catalog_status=state.catalog_status,
            default_top_k=self.default_top_k,
        )
        responses: dict[str, McpRetrieveResponse] = {}
        for track in planner_res.plan.tracks:
            if track.frozen and track.role in state.retrieval_responses:
                responses[track.role] = state.retrieval_responses[track.role]
            else:
                qargs = query_to_mcp_args(track.resolved_query(), use_bm25=self.use_bm25)
                res = await musa_session.call_tool('musa_retrieve', qargs)
                if res.isError:
                    raise RuntimeError(f'musa_retrieve failed for {track.role}: {res.content}')
                responses[track.role] = McpRetrieveResponse.model_validate_json(res.content[0].text)

        timeline = compose_timeline(
            planner_res.plan,
            responses,
            selection_mode=self.selection_mode,
            rank_overrides=rank_overrides,
        )
        return CompositionSessionState(
            catalog_status=state.catalog_status,
            planner_result=planner_res,
            plan=planner_res.plan,
            retrieval_responses=responses,
            timeline=timeline,
        )

    @staticmethod
    async def wait_for_reaper_bridge(reaper_session: Any, *, timeout_sec: float = 45.0) -> float:
        """Poll project_get_info until REAPER's Lua bridge answers."""
        t0 = time.time()
        deadline = t0 + timeout_sec
        while time.time() < deadline:
            res = await reaper_session.call_tool('project_get_info', {})
            if not res.isError:
                parsed = parse_mcp_tool_json(res)
                if parsed.get('success', False) and 'data' in parsed:
                    return round(time.time() - t0, 2)
            await asyncio.sleep(0.5)
        raise RuntimeError(f'REAPER Lua bridge did not respond within {timeout_sec:.0f}s')

    @staticmethod
    async def read_reaper_session(reaper_session: Any) -> dict[str, Any]:
        """Collect structured project, track, and item readback from REAPER."""
        proj = parse_mcp_tool_json(await reaper_session.call_tool('project_get_info', {}))
        tracks = parse_mcp_tool_json(await reaper_session.call_tool('track_get_all', {}))
        items = parse_mcp_tool_json(await reaper_session.call_tool('item_get_all', {'track_index': -1}))
        return {
            'project': proj.get('data', proj),
            'tracks': tracks.get('data', tracks),
            'items': items.get('data', items),
        }

    @staticmethod
    def _match_item_index(
        items_list: list[dict[str, Any]],
        track_index: int,
        position_sec: float,
    ) -> int | None:
        for item in items_list:
            if item.get('track_index') == track_index and math.isclose(
                float(item.get('position', -999.0)), float(position_sec), abs_tol=0.05
            ):
                return int(item['index'])
        return None

    async def apply_timeline_to_reaper(
        self,
        reaper_session: Any,
        timeline: CompositionTimeline,
        *,
        save_rpp: Path | None = None,
        only_track_names: set[str] | None = None,
    ) -> dict[str, Any]:
        """Execute a CompositionTimeline inside REAPER via the 18-tool musa-v1 profile."""
        placements: list[ClipPlacementOp] = [
            op
            for op in timeline.placements
            if only_track_names is None or op.track_name in only_track_names
        ]
        receipt: dict[str, Any] = {
            'load_loops': None,
            'item_trims': [],
            'item_duplicates': [],
            'mix_ops': [],
            'project_save_as': None,
        }

        if placements:
            sub_timeline = timeline.model_copy(update={'placements': placements})
            loops_payload = timeline_to_load_loops_payload(sub_timeline)
            load_res = parse_mcp_tool_json(
                await reaper_session.call_tool(
                    'load_loops',
                    {
                        'loops': json.dumps(loops_payload, allow_nan=False),
                        'project_bpm': timeline.project_bpm,
                        'match_tempo': True,
                    },
                )
            )
            receipt['load_loops'] = load_res

            # Map track names -> 0-based track indices.
            tracks_data = parse_mcp_tool_json(await reaper_session.call_tool('track_get_all', {}))
            track_index_by_name = {
                str(t['name']): int(t['index'])
                for t in tracks_data.get('data', {}).get('tracks', [])
            }

            # Apply trims and duplicates using fresh item_get_all lookups so index shifts never collide.
            for op in placements:
                t_idx = track_index_by_name.get(op.track_name)
                if t_idx is None:
                    continue
                if op.trim_length_sec is not None:
                    all_items = parse_mcp_tool_json(
                        await reaper_session.call_tool('item_get_all', {'track_index': -1})
                    ).get('data', {}).get('items', [])
                    item_idx = self._match_item_index(all_items, t_idx, op.loop_entry.position_sec)
                    if item_idx is not None:
                        trim_res = parse_mcp_tool_json(
                            await reaper_session.call_tool(
                                'item_set_length',
                                {'item_index': item_idx, 'length': float(op.trim_length_sec)},
                            )
                        )
                        receipt['item_trims'].append(
                            {'track_name': op.track_name, 'item_index': item_idx, 'length': op.trim_length_sec, 'result': trim_res}
                        )
                elif op.duplicate_count > 0:
                    all_items = parse_mcp_tool_json(
                        await reaper_session.call_tool('item_get_all', {'track_index': -1})
                    ).get('data', {}).get('items', [])
                    item_idx = self._match_item_index(all_items, t_idx, op.loop_entry.position_sec)
                    if item_idx is not None:
                        dup_res = parse_mcp_tool_json(
                            await reaper_session.call_tool(
                                'item_duplicate',
                                {'item_index': item_idx, 'count': int(op.duplicate_count), 'spacing_sec': 0.0},
                            )
                        )
                        receipt['item_duplicates'].append(
                            {'track_name': op.track_name, 'item_index': item_idx, 'count': op.duplicate_count, 'result': dup_res}
                        )

        # Apply track mix ops (volume + pan) for all tracks in timeline.mix_ops.
        tracks_data = parse_mcp_tool_json(await reaper_session.call_tool('track_get_all', {}))
        track_index_by_name = {
            str(t['name']): int(t['index'])
            for t in tracks_data.get('data', {}).get('tracks', [])
        }
        for mix in timeline.mix_ops:
            t_idx = track_index_by_name.get(mix.track_name)
            if t_idx is None:
                continue
            vol_res = parse_mcp_tool_json(
                await reaper_session.call_tool(
                    'track_set_volume',
                    {'track_index': t_idx, 'volume_db': float(mix.volume_db)},
                )
            )
            pan_res = parse_mcp_tool_json(
                await reaper_session.call_tool(
                    'track_set_pan',
                    {'track_index': t_idx, 'pan': float(mix.pan)},
                )
            )
            receipt['mix_ops'].append(
                {
                    'track_name': mix.track_name,
                    'track_index': t_idx,
                    'volume_db': mix.volume_db,
                    'pan': mix.pan,
                    'volume_result': vol_res,
                    'pan_result': pan_res,
                }
            )

        if save_rpp is not None:
            receipt['project_save_as'] = parse_mcp_tool_json(
                await reaper_session.call_tool('project_save_as', {'path': str(save_rpp)})
            )

        readback = await self.read_reaper_session(reaper_session)
        return {**readback, 'actions': receipt}

    async def apply_revision_to_reaper(
        self,
        reaper_session: Any,
        previous_plan: ArrangementPlan,
        revised_state: CompositionSessionState,
        *,
        save_rpp: Path | None = None,
    ) -> dict[str, Any]:
        """Replace items only on non-frozen tracks, leaving frozen tracks untouched."""
        non_frozen_tracks = {
            t.effective_track_name for t in revised_state.plan.tracks if not t.frozen
        }
        tracks_data = parse_mcp_tool_json(await reaper_session.call_tool('track_get_all', {}))
        track_index_by_name = {
            str(t['name']): int(t['index'])
            for t in tracks_data.get('data', {}).get('tracks', [])
        }

        deleted_items: list[dict[str, Any]] = []
        # Delete items on non-frozen tracks in descending global index order so indices remain valid.
        all_items = parse_mcp_tool_json(
            await reaper_session.call_tool('item_get_all', {'track_index': -1})
        ).get('data', {}).get('items', [])
        target_track_indices = {
            track_index_by_name[name]
            for name in non_frozen_tracks
            if name in track_index_by_name
        }
        to_delete = sorted(
            [item for item in all_items if int(item['track_index']) in target_track_indices],
            key=lambda item: int(item['index']),
            reverse=True,
        )
        for item in to_delete:
            idx = int(item['index'])
            del_res = parse_mcp_tool_json(
                await reaper_session.call_tool('item_delete', {'item_index': idx})
            )
            deleted_items.append({'item_index': idx, 'track_index': item['track_index'], 'result': del_res})

        result = await self.apply_timeline_to_reaper(
            reaper_session,
            revised_state.timeline,
            save_rpp=save_rpp,
            only_track_names=non_frozen_tracks,
        )
        result['actions']['deleted_items'] = deleted_items
        result['actions']['frozen_tracks'] = sorted(
            t.effective_track_name for t in revised_state.plan.tracks if t.frozen
        )
        result['actions']['revised_tracks'] = sorted(non_frozen_tracks)
        return result
