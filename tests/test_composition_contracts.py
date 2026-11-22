"""Offline unit tests for RM-009 ArrangementPlan and CompositionTimeline contracts."""
from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from musa.composition.contracts import (
    ArrangementPlan,
    ClipPlacementOp,
    CompositionError,
    CompositionTimeline,
    SectionSpec,
    TrackMixOp,
    TrackQuerySpec,
)
from musa.mcp.contracts import ReaperLoopEntry
from musa.retrieval.contracts import Query, Tempo


def _valid_plan_dict() -> dict:
    return {
        'user_prompt': '8-bar 120 BPM C major groove with intro and full section',
        'project_bpm': 120,
        'beats_per_bar': 4,
        'key': 'c',
        'total_bars': 8,
        'sections': [
            {'name': 'intro', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['drums', 'keys']},
            {'name': 'groove', 'start_bar': 4, 'end_bar': 8, 'active_roles': ['drums', 'bass', 'keys']},
        ],
        'tracks': [
            {
                'role': 'drums',
                'query': {'text': 'punchy drum loop', 'role': 'drums', 'bpm': {'target': 120, 'tolerance': 0.04}},
            },
            {
                'role': 'bass',
                'track_name': 'sub_bass',
                'query': {'text': 'warm analog bass', 'bpm': {'target': 120, 'tolerance': 0.04}, 'key': 'C'},
                'volume_db': -3.5,
                'pan': 0.0,
            },
            {
                'role': 'keys',
                'query': {'text': 'mellow electric keys', 'role': 'keys', 'bpm': {'target': 120}, 'key': 'C'},
                'frozen': True,
            },
        ],
        'rationale': '4-bar intro builds into full 3-track groove.',
    }


def test_arrangement_plan_json_roundtrip_and_key_normalization():
    raw_json = json.dumps(_valid_plan_dict())
    plan = ArrangementPlan.model_validate_json(raw_json)
    assert plan.schema_version == '1.0.0'
    assert plan.project_bpm == 120.0
    assert plan.key == 'C'
    assert plan.sections[0].length_bars == 4
    assert plan.track_by_role('drums').effective_track_name == 'drums'
    assert plan.track_by_role('bass').effective_track_name == 'sub_bass'
    assert plan.track_by_role('keys').frozen is True

    # resolved_query enforces strict track role when omitted inside query.
    bass_q = plan.track_by_role('bass').resolved_query()
    assert bass_q.role == 'bass'
    assert bass_q.key == 'C'

    # Round-trip JSON equality.
    reloaded = ArrangementPlan.model_validate_json(plan.model_dump_json())
    assert reloaded == plan


def test_arrangement_plan_rejects_extra_fields_and_invalid_constraints():
    bad = _valid_plan_dict()
    bad['unexpected'] = True
    with pytest.raises(ValidationError):
        ArrangementPlan.model_validate(bad)

    # Role mismatch between TrackQuerySpec and nested Query.
    with pytest.raises(ValidationError, match='must match query.role'):
        TrackQuerySpec(role='bass', query=Query(role='drums', text='kick'))

    # Section end_bar <= start_bar.
    with pytest.raises(ValidationError, match='end_bar must be > start_bar'):
        SectionSpec(name='bad', start_bar=4, end_bar=4, active_roles=['drums'])

    # Duplicate active roles in a section.
    with pytest.raises(ValidationError, match='duplicate active_roles'):
        SectionSpec(name='dup', start_bar=0, end_bar=4, active_roles=['drums', 'drums'])

    # Section exceeding total_bars.
    exceed = _valid_plan_dict()
    exceed['total_bars'] = 6
    with pytest.raises(ValidationError, match='exceeds total_bars'):
        ArrangementPlan.model_validate(exceed)

    # Section referencing role not present in tracks.
    missing_role = _valid_plan_dict()
    missing_role['sections'][1]['active_roles'].append('lead')
    with pytest.raises(ValidationError, match='missing from tracks'):
        ArrangementPlan.model_validate(missing_role)

    # Overlapping sections for the same role.
    overlap = _valid_plan_dict()
    overlap['sections'][1]['start_bar'] = 2
    with pytest.raises(ValidationError, match='overlapping sections'):
        ArrangementPlan.model_validate(overlap)

    # Duplicate track roles.
    dup_tracks = _valid_plan_dict()
    dup_tracks['tracks'].append({'role': 'drums', 'query': {'role': 'drums'}})
    with pytest.raises(ValidationError, match='duplicate track roles'):
        ArrangementPlan.model_validate(dup_tracks)

    # Invalid key rejected by frozen MUSA Key validator.
    bad_key = _valid_plan_dict()
    bad_key['key'] = 'H#major'
    with pytest.raises(ValidationError):
        ArrangementPlan.model_validate(bad_key)


def test_composition_timeline_contracts_and_invariants():
    entry = ReaperLoopEntry(
        track_name='drums',
        file_path='/abs/path/264751.wav',
        position_sec=0.0,
        source_bpm=125.0,
        match_tempo=True,
    )
    op = ClipPlacementOp(
        section_name='intro',
        role='drums',
        track_name='drums',
        sample_id='fsld:264751',
        retrieval_rank=1,
        loop_entry=entry,
        raw_duration_sec=1.92,
        effective_playrate=0.96,
        stretched_duration_sec=2.0,
        duplicate_count=3,
    )
    timeline = CompositionTimeline(
        selection_mode='playrate_aware',
        project_bpm=120.0,
        beats_per_bar=4,
        total_bars=8,
        placements=[op],
        mix_ops=[TrackMixOp(track_name='drums', role='drums', volume_db=0.0, pan=0.0)],
        errors=[
            CompositionError(
                role='bass',
                section_name='groove',
                code='no_eligible_loops',
                message='0 eligible loops returned',
            )
        ],
    )
    reloaded = CompositionTimeline.model_validate_json(timeline.model_dump_json())
    assert reloaded == timeline

    # Cannot combine duplicate_count > 0 with trim_length_sec.
    with pytest.raises(ValidationError, match='cannot set both'):
        ClipPlacementOp(
            section_name='intro',
            role='drums',
            track_name='drums',
            sample_id='fsld:264751',
            retrieval_rank=1,
            loop_entry=entry,
            raw_duration_sec=2.0,
            effective_playrate=1.0,
            stretched_duration_sec=2.0,
            duplicate_count=1,
            trim_length_sec=1.5,
        )

    # Duplicate mix_ops track_name rejected.
    with pytest.raises(ValidationError, match='duplicate track_name'):
        CompositionTimeline(
            project_bpm=120.0,
            total_bars=4,
            placements=[],
            mix_ops=[
                TrackMixOp(track_name='drums', role='drums', volume_db=0.0),
                TrackMixOp(track_name='drums', role='drums', volume_db=-2.0),
            ],
        )

    # Strict Query contract reuse inside TrackQuerySpec.
    spec = TrackQuerySpec(role='lead', query=Query(role='lead', bpm=Tempo(target=120.0)))
    assert spec.resolved_query().bpm.tolerance == 0.04
