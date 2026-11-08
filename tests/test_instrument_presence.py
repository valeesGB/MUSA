"""Presence semantics, low-score calibration, ranking ties and leakage checks."""
import copy

import pytest

from scripts import validate_instrument_presence as v


def test_sparse_annotations_never_imply_absence():
    assert v.known_label(None) is None
    assert v.known_label({'relevance': '.5', 'num_responses': '3'}) is None
    assert v.known_label({'relevance': '1', 'num_responses': '2'}) is None
    assert v.known_label({'relevance': '.8', 'num_responses': '3'}) == 1
    assert v.known_label({'relevance': '.2', 'num_responses': '3'}) == 0


def fixture():
    rows = [dict(id=i, labels={'organ':y}) for i,y in [('p',1),('n',0),('u',None)]]
    predictions = {i:dict(scores=[s],error=None) for i,s in [('p',.014),('n',.002),('u',.9)]}
    return rows,predictions


def test_fit_includes_sub_005_scores_and_excludes_unknown():
    rows, predictions = fixture()
    threshold = v.fit(rows,predictions,'organ',0)
    assert threshold == .014
    metrics = v.measure(rows,predictions,'organ',0,threshold)
    assert metrics['precision'] == metrics['recall'] == 1
    assert metrics['known'] == 2 and metrics['unknown'] == 1
    assert metrics['unknown_predicted'] == 1
    assert metrics['known_fraction'] == 2/3
    rows[0]['labels']['organ'] = None
    assert v.fit(rows,predictions,'organ',0) is None


def test_failures_keep_recall_denominator_and_ranking_coverage():
    rows,predictions = fixture()
    predictions['p'] = dict(scores=None,error='failed')
    m=v.measure(rows,predictions,'organ',0,.01)
    assert m['recall'] == 0 and m['failures'] == 1
    assert m['precision'] is None and m['precision_ci95'] is None
    assert m['ranking_scored'] == 1 and m['average_precision'] is None


def test_ranking_ties_and_reversal():
    assert v.ranking([(1,.5),(0,.5)]) == dict(auroc=.5,average_precision=.5)
    assert v.ranking([(1,.8),(0,.2)]) == dict(auroc=1,average_precision=1)
    assert v.ranking([(1,.2),(0,.8)]) == dict(auroc=0,average_precision=.5)
    assert v.ranking([(1,.2)]) == dict(auroc=None,average_precision=None)


def test_wilson_exposes_small_sample_uncertainty():
    low,high=v.wilson(5,5)
    assert low == pytest.approx(.5655175352)
    assert high == pytest.approx(1.)
    assert v.wilson(0,0) is None


@pytest.mark.parametrize('key',['id','group','artist','sha256'])
def test_split_rejects_related_recordings_and_byte_duplicates(key):
    rows = {s:[dict(id=s,group=s,artist=s,sha256=s)] for s in ['development','heldout']}
    v.validate_split(rows)
    rows['heldout'][0][key] = rows['development'][0][key]
    with pytest.raises(ValueError,match='overlap'):
        v.validate_split(rows)


def test_heldout_changes_do_not_change_fit():
    rows,ps=fixture()
    first=v.fit(rows,ps,'organ',0)
    heldout=copy.deepcopy(ps)
    heldout['p']['scores']=[.00001]
    assert v.fit(rows,ps,'organ',0) == first
