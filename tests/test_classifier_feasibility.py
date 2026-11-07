"""Offline checks for feasibility denominators, integrity and split isolation."""
import copy
import json

import pytest

from scripts import validate_instrument_classifiers as validation


def test_failed_prediction_retains_positive_and_fixed_denominator():
    rows = [{'id': 'a', 'labels': ['pia']}, {'id': 'b', 'labels': ['pia']},
            {'id': 'c', 'labels': ['gel']}]
    predictions = {'a': {'scores': [0.8], 'error': None},
                   'b': {'scores': None, 'error': 'decode failed'},
                   'c': {'scores': [0.7], 'error': None}}
    result = validation.metrics(rows, predictions, 'pia', 0, 0.5)
    assert (result['tp'], result['fp'], result['fn']) == (1, 1, 1)
    assert result['recall'] == result['precision'] == 0.5
    assert result['predicted_fraction'] == result['successful_fraction'] == 2 / 3
    assert result['failures'] == 1
    empty = validation.metrics(rows, predictions, 'pia', 0, 0.9)
    assert empty['precision'] is None
    assert empty['recall'] == 0


def fixture_artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(validation, 'ARTIFACTS', tmp_path)
    protocol = {'reference_labels': {'pia': ['piano', 'Piano']},
                'threshold_grid': [0.1, 0.5, 0.9], 'decision': 'no-go fixture'}
    validation.save(tmp_path / 'protocol.json', protocol)
    for split, identity in [('development', 'dev'), ('heldout', 'test')]:
        validation.save(tmp_path / f'{split}.json', [dict(id=identity, labels=['pia'], sha256=identity)])
    for name, label in [('essentia', 'piano'), ('panns', 'Piano')]:
        artifact = dict(vocabulary=[label], init_seconds=0,
            protocol_sha256=validation.digest(tmp_path / 'protocol.json'),
            manifests={s: validation.digest(tmp_path / f'{s}.json') for s in ['development', 'heldout']},
            predictions=[dict(id=i, scores=[0.6], error=None, seconds=0) for i in ['dev', 'test']])
        validation.save(tmp_path / f'{name}.json', artifact)
    return protocol


def test_threshold_choice_does_not_read_heldout_scores(tmp_path, monkeypatch):
    protocol = fixture_artifacts(tmp_path, monkeypatch)
    validation.summarize(protocol)
    first = json.loads((tmp_path / 'summary.json').read_text())
    artifact = json.loads((tmp_path / 'essentia.json').read_text())
    artifact['predictions'][1]['scores'] = [0.01]
    validation.save(tmp_path / 'essentia.json', artifact)
    validation.summarize(protocol)
    second = json.loads((tmp_path / 'summary.json').read_text())
    a = first['models']['essentia']['classes']['pia']
    b = second['models']['essentia']['classes']['pia']
    assert a['threshold'] == b['threshold'] == 0.5
    assert a['heldout']['recall'] == 1 and b['heldout']['recall'] == 0
    assert second['eligible_targets'] == [] and second['decision'] == 'no-go'


@pytest.mark.parametrize('mutation', ['protocol', 'manifest', 'missing', 'duplicate', 'cross_split_audio'])
def test_replay_rejects_changed_or_incomplete_evidence(tmp_path, monkeypatch, mutation):
    protocol = fixture_artifacts(tmp_path, monkeypatch)
    if mutation in ['protocol', 'manifest']:
        name = 'protocol.json' if mutation == 'protocol' else 'heldout.json'
        with (tmp_path / name).open('a') as stream:
            stream.write('\n')
    elif mutation == 'cross_split_audio':
        rows = json.loads((tmp_path / 'heldout.json').read_text())
        rows[0]['sha256'] = 'dev'
        validation.save(tmp_path / 'heldout.json', rows)
    else:
        path = tmp_path / 'essentia.json'
        artifact = json.loads(path.read_text())
        if mutation == 'missing':
            artifact['predictions'].pop()
        else:
            artifact['predictions'].append(copy.deepcopy(artifact['predictions'][0]))
        validation.save(path, artifact)
    with pytest.raises(ValueError):
        validation.summarize(protocol)


@pytest.mark.parametrize('mutation', ['nan', 'range', 'shape', 'split', 'error'])
def test_replay_rejects_invalid_saved_prediction(tmp_path, monkeypatch, mutation):
    protocol = fixture_artifacts(tmp_path, monkeypatch)
    path = tmp_path / 'essentia.json'
    artifact = json.loads(path.read_text())
    prediction = artifact['predictions'][0]
    if mutation == 'nan':
        # JSON's parser accepts NaN; the metric replay must reject it.
        prediction['scores'] = [float('nan')]
    elif mutation == 'range':
        prediction['scores'] = [1.2]
    elif mutation == 'shape':
        prediction['scores'] = []
    elif mutation == 'split':
        prediction['split'] = 'heldout'
    else:
        prediction['error'] = 'failed but retained a score'
    path.write_text(json.dumps(artifact))
    with pytest.raises(ValueError):
        validation.summarize(protocol)
