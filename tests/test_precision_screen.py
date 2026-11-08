"""Precision-policy abstention, stratified uncertainty and fresh-data integrity."""
import copy
import math

import pytest

from scripts import validate_instrument_presence as presence
from scripts import validate_precision_screen as v

RULE = dict(minimum_predicted=20, minimum_precision=.95, minimum_precision_wilson95_lower=.8)


def sample(labels_scores):
    rows = [dict(id=str(i),labels={'piano':y}) for i,(y,_) in enumerate(labels_scores)]
    ps = {str(i):dict(scores=[s],error=None) for i,(_,s) in enumerate(labels_scores)}
    return rows,ps


def test_precision_rule_sacrifices_recall_instead_of_maximizing_f1():
    rows,ps=sample([(1,.9)]*20+[(1,.1)]*10+[(0,.85)]+[(0,.2)]*9+[(0,.01)]*20)
    assert presence.fit(rows,ps,'piano',0)==.1
    result=v.precision_fit(rows,ps,'piano',0,RULE)
    assert result['threshold']==.9
    selected=[c for c in result['candidates'] if c['threshold']==.9][0]
    assert selected['metrics']['precision']==1
    assert selected['metrics']['recall']==2/3


def test_precision_rule_abstains_without_relaxing_support():
    rows,ps=sample([(1,.9)]*19+[(0,.1)]*19+[(None,.99)])
    result=v.precision_fit(rows,ps,'piano',0,RULE)
    assert result['threshold'] is None
    assert result['disposition']=='development abstention'
    assert not any(c['feasible'] for c in result['candidates'])


def test_exact_stratified_bounds_have_known_zero_error_endpoints():
    alpha=.05/8
    b=v.bounds(120,0,120,120)
    tpr=alpha**(1/120)
    fpr=1-alpha**(1/120)
    assert b['tpr_lower']==pytest.approx(tpr)
    assert b['fpr_upper']==pytest.approx(fpr)
    assert b['standardized_precision_lower']==pytest.approx(tpr/(tpr+fpr))
    assert v.bounds(119,1,120,120)['standardized_precision_lower'] < b['standardized_precision_lower']
    assert v.bounds(0,120,120,120)['standardized_precision_lower']==0
    assert v.bounds(0,0,0,0)['standardized_precision_lower'] is None


def test_confirmation_uses_joint_component_bounds_and_keeps_domain_gate():
    m=dict(tp=110,fp=2,positives=120,negatives=120,predicted=112,failures=0,average_precision=.95)
    acceptance=dict(minimum_positive=120,minimum_negative=120,minimum_predicted=60,
                    precision_lower=.8,recall_lower=.6,minimum_ap=.8)
    r=v.assess(m,.5,acceptance)
    assert r['reference_eligible'] and not r['generated_domain_eligible']
    assert v.assess(m,None,acceptance)['disposition']=='development abstention'
    failed=copy.deepcopy(m);failed['failures']=1
    assert v.assess(failed,.5,acceptance)['disposition']=='inference failure'
    short=copy.deepcopy(m);short['positives']=119
    assert v.assess(short,.5,acceptance)['disposition']=='insufficient evidence'


def frozen_fixture(tmp_path,monkeypatch):
    monkeypatch.setattr(v,'OUT',tmp_path)
    rows=[dict(id='a'),dict(id='b')]
    v.write(tmp_path/'protocol.json',{})
    v.write(tmp_path/'heldout.json',rows)
    v.write(tmp_path/'thresholds.json',{})
    frozen={'models':{'essentia':{'vocabulary':['piano']}}}
    artifact=dict(vocabulary=['piano'],protocol_sha256=v.digest(tmp_path/'protocol.json'),
        manifest_sha256=v.digest(tmp_path/'heldout.json'),thresholds_sha256=v.digest(tmp_path/'thresholds.json'),
        predictions=[dict(id=r['id'],scores=[.8],error=None) for r in rows])
    v.write(tmp_path/'essentia-heldout.json',artifact)
    return rows,frozen,artifact


@pytest.mark.parametrize('mutation',['partial','duplicate','nan','shape','error','vocabulary','thresholds'])
def test_replay_rejects_incomplete_or_altered_evidence(tmp_path,monkeypatch,mutation):
    rows,frozen,a=frozen_fixture(tmp_path,monkeypatch)
    assert len(v.predictions_checked('essentia',rows,frozen))==2
    if mutation=='partial':a['predictions'].pop()
    elif mutation=='duplicate':a['predictions'].append(a['predictions'][0])
    elif mutation=='nan':a['predictions'][0]['scores']=[float('nan')]
    elif mutation=='shape':a['predictions'][0]['scores']=[]
    elif mutation=='error':a['predictions'][0]['error']='failed with scores'
    elif mutation=='vocabulary':a['vocabulary']=['Organ']
    else:(tmp_path/'thresholds.json').write_text('changed')
    # JSON parser accepts NaN; replay must independently reject it.
    import json
    (tmp_path/'essentia-heldout.json').write_text(json.dumps(a))
    with pytest.raises(ValueError):v.predictions_checked('essentia',rows,frozen)


@pytest.mark.parametrize('key',['artist','group','id','sha256'])
def test_fresh_references_exclude_all_prior_artists_and_recordings(tmp_path,monkeypatch,key):
    monkeypatch.setattr(v,'ROOT',tmp_path)
    monkeypatch.setattr(v,'V2',tmp_path/'v2')
    for split in ['development','heldout']:
        v.write(tmp_path/'v2'/f'{split}.json',[dict(id=split,artist=split,group=split,sha256=split)])
        v.write(tmp_path/'benchmarks/classifier-feasibility-v1'/f'{split}.json',[])
    rows=[dict(id='fresh',artist='fresh',group='fresh',sha256='fresh')]
    v.check_freshness(rows)
    rows[0][key]='heldout'
    with pytest.raises(ValueError,match='overlap'):v.check_freshness(rows)
