"""Offline unit tests for RM-009 provider-agnostic LLM Query Planner."""
from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pytest
import requests

from musa.composition.contracts import ArrangementPlan
from musa.mcp.contracts import CatalogStatus
from musa.planner import (
    MockPlannerBackend,
    OpenAICompatibleBackend,
    PlannerValidationError,
    QueryPlanner,
    extract_json_text,
)


def _status(*, encoder_loaded: bool = True, descriptors_loaded: bool = False) -> CatalogStatus:
    return CatalogStatus(
        catalog='proxy',
        bundle_dir='/tmp/bundle',
        audio_root='/tmp/root',
        artifact_references=['audio.manifest.json'],
        candidate_count=400,
        encoder_loaded=encoder_loaded,
        encoder_verified=encoder_loaded,
        descriptors_loaded=descriptors_loaded,
        artifact_failure_count=0,
    )


def _sample_plan_dict(*, with_lfer: bool = False, with_text: bool = True, bass_frozen: bool = False) -> dict:
    bass_q: dict = {'role': 'bass', 'bpm': {'target': 120.0, 'tolerance': 0.04}, 'key': 'C', 'top_k': 5}
    drums_q: dict = {'role': 'drums', 'bpm': {'target': 120.0, 'tolerance': 0.04}, 'top_k': 5}
    if with_text:
        bass_q['text'] = 'warm deep bass groove'
        drums_q['text'] = 'punchy rhythmic drum loop'
    if with_lfer:
        bass_q['lfer'] = {'lower': 0.5}
    return {
        'user_prompt': '8-bar 120 BPM C major groove',
        'project_bpm': 120.0,
        'beats_per_bar': 4,
        'key': 'C',
        'total_bars': 8,
        'sections': [
            {'name': 'intro', 'start_bar': 0, 'end_bar': 4, 'active_roles': ['drums']},
            {'name': 'groove', 'start_bar': 4, 'end_bar': 8, 'active_roles': ['drums', 'bass']},
        ],
        'tracks': [
            {'role': 'drums', 'query': drums_q, 'frozen': False},
            {'role': 'bass', 'query': bass_q, 'frozen': bass_frozen, 'volume_db': -3.0},
        ],
    }


def test_plan_valid_and_markdown_fenced_json():
    fenced = '```json\n' + json.dumps(_sample_plan_dict()) + '\n```'
    assert extract_json_text(fenced).startswith('{')

    backend = MockPlannerBackend(fenced)
    planner = QueryPlanner(backend, max_retries=2)
    result = planner.plan('8-bar 120 BPM C major groove', catalog_status=_status(encoder_loaded=True))

    assert result.attempts == 1
    assert result.backend == 'mock'
    assert result.plan.project_bpm == 120.0
    assert [s.name for s in result.plan.sections] == ['intro', 'groove']
    assert len(backend.calls) == 1


def test_plan_bounded_repair_retry_recovers_and_exhaustion_fails_explicitly():
    bad_extra = _sample_plan_dict()
    bad_extra['unexpected_key'] = 123
    valid = _sample_plan_dict()

    # Attempt 1 invalid JSON, attempt 2 extra field, attempt 3 valid -> succeeds within max_retries=2.
    backend = MockPlannerBackend(['{not valid json', bad_extra, valid])
    planner = QueryPlanner(backend, max_retries=2)
    result = planner.plan('8-bar 120 BPM C major groove', catalog_status=_status())
    assert result.attempts == 3
    assert len(backend.calls) == 3
    assert 'failed strict ArrangementPlan validation' in backend.calls[2][-1]['content']

    # Exhausting retries raises PlannerValidationError with full diagnostics.
    always_bad = MockPlannerBackend(['{bad', '{still bad', '{nope'])
    planner_strict = QueryPlanner(always_bad, max_retries=2)
    with pytest.raises(PlannerValidationError) as exc_info:
        planner_strict.plan('8-bar 120 BPM C major groove')
    assert exc_info.value.attempts == 3
    assert len(exc_info.value.diagnostics) == 3


def test_descriptors_and_encoder_catalog_guards():
    # Acoustic bounds rejected when descriptors_loaded=False, repaired on retry 2.
    with_lfer = _sample_plan_dict(with_lfer=True)
    clean = _sample_plan_dict(with_lfer=False)
    backend = MockPlannerBackend([with_lfer, clean])
    planner = QueryPlanner(backend, max_retries=2)
    result = planner.plan(
        'bass boosted 120 BPM groove',
        catalog_status=_status(encoder_loaded=True, descriptors_loaded=False),
    )
    assert result.attempts == 2
    assert result.plan.track_by_role('bass').query.lfer is None

    # Allowed when descriptors_loaded=True.
    backend_ok = MockPlannerBackend(with_lfer)
    result_ok = QueryPlanner(backend_ok, max_retries=0).plan(
        'bass boosted 120 BPM groove',
        catalog_status=_status(encoder_loaded=True, descriptors_loaded=True),
    )
    assert result_ok.plan.track_by_role('bass').query.lfer.lower == 0.5

    # Text rejected when encoder_loaded=False.
    backend_no_enc = MockPlannerBackend([_sample_plan_dict(with_text=True), _sample_plan_dict(with_text=False)])
    result_no_enc = QueryPlanner(backend_no_enc, max_retries=1).plan(
        '120 BPM groove',
        catalog_status=_status(encoder_loaded=False, descriptors_loaded=False),
    )
    assert result_no_enc.attempts == 2
    assert result_no_enc.plan.track_by_role('bass').query.text is None


def test_revision_preserves_frozen_tracks_and_rejects_mutated_frozen_query():
    prev_plan = ArrangementPlan.model_validate(_sample_plan_dict())

    # Attempt 1 illegally mutates frozen drums query; attempt 2 preserves drums frozen and updates bass.
    bad_rev = _sample_plan_dict()
    bad_rev['tracks'][0]['frozen'] = True
    bad_rev['tracks'][0]['query']['text'] = 'totally different drums'

    good_rev = _sample_plan_dict()
    good_rev['tracks'][0]['frozen'] = True
    good_rev['tracks'][1]['frozen'] = False
    good_rev['tracks'][1]['query']['text'] = 'punchy sub bass synth'

    backend = MockPlannerBackend([bad_rev, good_rev])
    planner = QueryPlanner(backend, max_retries=2)
    result = planner.revise(
        prev_plan,
        'Keep the drums frozen, make the bass a punchier sub synth',
        session_readback={'track_count': 2},
        catalog_status=_status(),
    )
    assert result.attempts == 2
    assert result.plan.track_by_role('drums').frozen is True
    assert result.plan.track_by_role('drums').query.text == 'punchy rhythmic drum loop'
    assert result.plan.track_by_role('bass').frozen is False
    assert result.plan.track_by_role('bass').query.text == 'punchy sub bass synth'


def test_openai_compatible_backend_http_payload_and_api_key_redaction(monkeypatch):
    secret = 'sk-test-super-secret-key-999'
    monkeypatch.setenv('MUSA_LLM_BASE_URL', 'https://example.invalid/v1/')
    monkeypatch.setenv('MUSA_LLM_API_KEY', secret)
    monkeypatch.setenv('MUSA_LLM_MODEL', 'test-model-1')

    backend = OpenAICompatibleBackend()
    assert secret not in repr(backend)
    assert '<redacted>' in repr(backend)

    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        'choices': [{'message': {'content': json.dumps(_sample_plan_dict())}}],
    }

    with patch('musa.planner.backends.requests.post', return_value=mock_resp) as post_mock:
        planner = QueryPlanner(backend, max_retries=1)
        result = planner.plan('8-bar 120 BPM C major groove', catalog_status=_status())
        assert result.attempts == 1
        assert result.backend == 'openai_compatible'
        assert result.model == 'test-model-1'

        called_url = post_mock.call_args.args[0]
        called_headers = post_mock.call_args.kwargs['headers']
        called_json = post_mock.call_args.kwargs['json']
        assert called_url == 'https://example.invalid/v1/chat/completions'
        assert called_headers['Authorization'] == f'Bearer {secret}'
        assert called_json['model'] == 'test-model-1'
        assert called_json['temperature'] == 0.0
        assert called_json['response_format'] == {'type': 'json_object'}

    # Network error and HTTP 401 scrub API key from raised RuntimeError.
    with patch(
        'musa.planner.backends.requests.post',
        side_effect=requests.ConnectionError(f'failed with key {secret}'),
    ):
        with pytest.raises(RuntimeError) as err_conn:
            backend.complete_json([{'role': 'user', 'content': 'hi'}], {})
        assert secret not in str(err_conn.value)
        assert '<redacted>' in str(err_conn.value)

    err_resp = MagicMock()
    err_resp.status_code = 401
    err_resp.text = f'Unauthorized token {secret}'
    with patch('musa.planner.backends.requests.post', return_value=err_resp):
        with pytest.raises(RuntimeError) as err_http:
            backend.complete_json([{'role': 'user', 'content': 'hi'}], {})
        assert secret not in str(err_http.value)
        assert '<redacted>' in str(err_http.value)
