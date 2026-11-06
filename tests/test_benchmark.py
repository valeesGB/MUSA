import json
import shutil
from pathlib import Path
import pytest
from musa.evaluation.benchmark import (validate,verify_freeze,project_query,rank_candidates,
                                      slot_metrics,latency_summary)
from musa.retrieval.contracts import Query

ROOT = Path(__file__).resolve().parents[1]/'benchmarks/v1'


def test_frozen_category_coverage():
    assert all(sum(v.values()) == 14 for v in validate(ROOT).values())
    assert len(verify_freeze(ROOT)['sha256']) == 64


def test_lock_detects_any_protocol_edit(tmp_path):
    shutil.copytree(ROOT,tmp_path/'b')
    (tmp_path/'b/protocol.md').write_text('changed')
    with pytest.raises(ValueError,match='freeze'):
        verify_freeze(tmp_path/'b')


@pytest.mark.parametrize('mutation',['duplicate','category','schema','missing'])
def test_split_validation(tmp_path,mutation):
    shutil.copytree(ROOT,tmp_path/'b'); p=tmp_path/'b/evaluation.json'
    d=json.loads(p.read_text())
    if mutation=='duplicate':
        dev=json.loads((ROOT/'development.json').read_text())
        d['queries'][0]['query']=dev['queries'][0]['query']
    elif mutation=='category': d['queries'][0]['category']='semantic'
    elif mutation=='schema': d['queries'][0]['query']['invalid']=True
    else: d['queries'].pop()
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError): validate(tmp_path/'b')


def test_projection_and_ranking():
    configs=json.loads((ROOT/'configurations.json').read_text())['configurations']
    q=Query(role='bass',lfer={'lower':.5})
    assert project_query(q,configs['A'])['ignored']==['lfer','role']
    assert 'lfer' not in project_query(q,configs['C'])['query']
    assert rank_candidates(['b','a'],configs['D'],has_text=False)==['a','b']
    assert rank_candidates(['b','a'],configs['A'],{'a':.1,'b':.2})==['b','a']
    assert rank_candidates(['b','a'],configs['D'],{'a':.1,'b':.2},{'a':1.,'b':0.})==['a','b']
    with pytest.raises(ValueError): rank_candidates(['a'],configs['D'],{'a':1.},{})


def test_denominators_and_unknown_labels():
    r=slot_metrics([dict(failed=False,returned=2,passes=1,eligible=1,matches=1),
                    dict(failed=False,returned=0,passes=0,eligible=0,matches=0),
                    dict(failed=True,returned=0,passes=0,eligible=0,matches=0)],5)
    assert r['slots']==15 and r['slot_compliance']==1/15
    assert r['annotation_agreement']==1 and r['eligibility_coverage']==1/15
    assert r['failure_rate']==r['empty_rate']==1/3
    assert slot_metrics([],5)['annotation_agreement'] is None
    with pytest.raises(ValueError): slot_metrics([dict(failed=True,returned=1,passes=0,eligible=0,matches=0)],5)


def test_latency_nearest_rank():
    assert latency_summary(list(range(1,21))) == {'n':20,'median_ms':10.5,'p95_ms':19}
    assert latency_summary([])['p95_ms'] is None
    with pytest.raises(ValueError): latency_summary([float('nan')])
