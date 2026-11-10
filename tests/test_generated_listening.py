from copy import deepcopy

import pytest

from musa.generated.listening import (
    empty_response, validate_responses, convert_responses,
    validate_resource_addendum,
)


def completed(opaque='clip-0123456789abcdef'):
    response = empty_response(opaque)
    response['observed_at'] = '2026-11-09T12:00:00+00:00'
    role = response['observations']['role']
    role['state'] = 'multiple'
    role['presence'] = {'bass': 'present', 'drums': 'absent', 'keys': 'present', 'lead': 'unknown'}
    role['function_description'] = 'Low foundation and chordal accompaniment'
    response['observations']['instrument'].update(description='bass guitar and piano', state='known')
    response['observations']['bpm'].update(value=110, state='known')
    response['observations']['key'].update(value=None, state='unknown')
    return response


def test_validate_explicit_roles_and_multiple_observations():
    response = completed()
    assert validate_responses([response], [response['opaque_id']]) == {response['opaque_id']}


@pytest.mark.parametrize('mutation', ['unknown_id', 'duplicate', 'missing_role', 'invalid_presence', 'missing_state', 'bad_bpm', 'nonfinite_bpm', 'unknown_with_value'])
def test_reject_invalid_responses(mutation):
    response = completed()
    ids = [response['opaque_id']]
    rows = [response]
    if mutation == 'unknown_id': response['opaque_id'] = 'clip-ffffffffffffffff'
    elif mutation == 'duplicate': rows = [response, deepcopy(response)]
    elif mutation == 'missing_role': response['observations']['role']['presence'].pop('lead')
    elif mutation == 'invalid_presence': response['observations']['role']['presence']['lead'] = None
    elif mutation == 'missing_state': response['observations']['bpm']['state'] = None
    elif mutation == 'bad_bpm': response['observations']['bpm'].update(value=0, state='known')
    elif mutation == 'nonfinite_bpm': response['observations']['bpm'].update(value=float('nan'), state='known')
    elif mutation == 'unknown_with_value': response['observations']['bpm'].update(value=110, state='unknown')
    with pytest.raises(ValueError):
        validate_responses(rows, ids)


def test_converter_preserves_per_role_absence_and_unknown():
    response = completed()
    mapping = {'items': [dict(opaque_id=response['opaque_id'], source_sample_id='synthetic:test:a',
        source_audio_id='audio-a', sha256='0'*64)]}
    resource = {'path': 'resources/addendum.json', 'sha256': '1'*64}
    rows = convert_responses([response], mapping, resource, 'listener-01', 'independent-audio')
    assert len(rows) == 4
    role = next(row for row in rows if row['field'] == 'role')
    assert role['role_presence'] == response['observations']['role']['presence']
    assert role['roles'] == ['bass', 'keys']
    assert role['state'] == 'multiple'
    assert {row['field'] for row in rows} == {'role', 'instrument', 'bpm', 'key'}


def test_known_role_converts_as_scalar():
    response = completed()
    response['observations']['role']['state'] = 'known'
    response['observations']['role']['presence'] = {'bass': 'absent', 'drums': 'present', 'keys': 'absent', 'lead': 'unknown'}
    mapping = {'items': [dict(opaque_id=response['opaque_id'], source_sample_id='synthetic:test:a',
        source_audio_id='audio-a', sha256='0'*64)]}
    rows = convert_responses([response], mapping, {'path': 'x.json', 'sha256': '1'*64}, 'listener-01', 'method')
    role = next(row for row in rows if row['field'] == 'role')
    assert role['value'] == 'drums' and role['state'] == 'known'


@pytest.mark.parametrize('state,presence', [
    ('ambiguous', {'bass': 'present', 'drums': 'unknown', 'keys': 'absent', 'lead': 'unknown'}),
    ('unknown', {'bass': 'unknown', 'drums': 'unknown', 'keys': 'unknown', 'lead': 'unknown'}),
    ('out_of_taxonomy', {'bass': 'absent', 'drums': 'absent', 'keys': 'absent', 'lead': 'absent'}),
])
def test_non_scalar_role_states_survive_conversion(state, presence):
    response = completed()
    response['observations']['role']['state'] = state
    response['observations']['role']['presence'] = presence
    mapping = {'items': [dict(opaque_id=response['opaque_id'], source_sample_id='synthetic:test:a',
        source_audio_id='audio-a', sha256='0'*64)]}
    rows = convert_responses([response], mapping, {'path': 'x.json', 'sha256': '1'*64}, 'listener-01', 'method')
    role = next(row for row in rows if row['field'] == 'role')
    assert role['value'] is None and role['state'] == state
    assert role['role_presence'] == presence


def test_conversion_resource_gate_rejects_template_and_accepts_complete_fixture():
    with pytest.raises(ValueError, match='approved resource addendum'):
        validate_resource_addendum(dict(status='unapproved_template', method='TODO'))
    assert validate_resource_addendum(dict(status='approved', method='fixture method',
        listener_competence='synthetic fixture only', ratings_per_item=2,
        adjudication='fixture reviewer', budget='synthetic zero-cost fixture'))
