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


def test_summary_replays_frozen_thresholds_and_rejects_heldout_manifest_change(tmp_path,monkeypatch):
    monkeypatch.setattr(v,'OUT',tmp_path)
    protocol={'targets':{'piano':['piano','Piano'],'strings':['strings','String section']}}
    v.save(tmp_path/'protocol.json',protocol)
    refs={s:[dict(id=f'{s}-{i}',group=f'{s}-{i}',artist=f'{s}-{i}',sha256=f'{s}-{i}',
                  labels={'piano':int(i<30),'strings':None}) for i in range(60)]
          for s in ['development','heldout']}
    for split,rows in refs.items():
        v.save(tmp_path/f'{split}.json',rows)
    for name,vocab in [('essentia',['piano','strings']),('panns',['Piano','String section'])]:
        fields = ['v1_replay_max_abs','direct_forward_max_abs','decode_channel_mean_resample_max_abs'] if name=='panns' else ['v1_replay_max_abs','default_explicit_embedding_max_abs','mean_aggregation_max_abs']
        v.save(tmp_path/f'{name}-inference-audit.json',dict(
            protocol_sha256=v.digest(tmp_path/'protocol.json'),
            checks=[dict.fromkeys(fields,0) for _ in range(9)],predictions=[{'error':None}]))
        for split,rows in refs.items():
            v.save(tmp_path/f'{name}-{split}.json',dict(vocabulary=vocab,
                protocol_sha256=v.digest(tmp_path/'protocol.json'),
                manifest_sha256=v.digest(tmp_path/f'{split}.json'),
                predictions=[dict(id=r['id'],scores=[.01 if r['labels']['piano'] else .001,.9],error=None) for r in rows]))
        v.save(tmp_path/f'{name}-thresholds.json',dict(thresholds={'piano':.01,'strings':None},
            development_predictions_sha256=v.digest(tmp_path/f'{name}-development.json'),
            protocol_sha256=v.digest(tmp_path/'protocol.json'),
            manifests={s:v.digest(tmp_path/f'{s}.json') for s in refs}))
    v.summarize(protocol)
    result=v.read(tmp_path/'summary.json')['models']['essentia']
    assert result['piano']['disposition'].startswith('reference-domain criteria met')
    assert not result['piano']['eligible_for_generated_screen']
    assert result['strings']['disposition']=='insufficient evidence'
    assert result['strings']['splits']['heldout']['known']==0
    heldout=tmp_path/'heldout.json'
    heldout.write_text(heldout.read_text()+'\n')
    with pytest.raises(ValueError,match='threshold provenance'):
        v.summarize(protocol)
