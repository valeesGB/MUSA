"""Hand-calculated original-request metrics and empty ablation projections."""
import json
from pathlib import Path
from types import SimpleNamespace as N
import pytest
from musa.evaluation.runner import execution, measurements, aggregate, observe
from musa.retrieval.contracts import Query

CONFIGS=json.loads((Path(__file__).resolve().parents[1]/'benchmarks/v1/configurations.json').read_text())['configurations']


def sample(sid,role,eligible,bpm=None):
    return N(memberships=[N(catalog='proxy',role=role,bpm=bpm,key=None,
        labels={f:N(evaluation_eligible=eligible) for f in ('role','bpm','key')})])


def test_empty_projection_and_b_text_record():
    original=Query(role='bass')
    projected,q=execution(original,CONFIGS['A'],'A')
    assert q is None and 'role' not in projected['query']
    assert original.role=='bass'
    projected,q=execution(Query(text='bass groove'),CONFIGS['B'],'B')
    assert q is None and 'text' not in projected['query']
    assert execution(Query(lfer={'lower':.5}),CONFIGS['C'],'C')[1] is None


def test_original_ignored_constraint_unknowns_and_failure_denominators():
    samples={'fsld:1':sample('fsld:1','bass',True), 'fsld:2':sample('fsld:2','drums',False)}
    base=dict(configuration='A',category='role-only',original_query=Query(role='bass').model_dump(mode='json'),error=None)
    outcomes=[dict(base,ids=['fsld:1','fsld:2']),dict(base,ids=[]),dict(base,ids=[],error='failed')]
    result=aggregate(outcomes,samples,{},'proxy',{('fsld:1','role'):1})['A']['all']['3']
    role=result['fields']['role']
    assert role['queries']==3 and role['slots']==9 and role['returned']==2
    assert role['passes']==1 and role['slot_compliance']==1/9
    assert role['returned_compliance']==.5
    assert role['eligible']==role['eligible_single_annotator']==1
    assert role['annotation_agreement']==1 and role['annotation_lower_bound']==1/9
    assert result['coverage']['failure_rate']==result['coverage']['empty_rate']==1/3


def test_category_macro_differs_from_query_macro():
    samples={'fsld:1':sample('fsld:1','bass',True)}
    def row(category,ids):
        return dict(configuration='D',category=category,original_query=Query(role='bass').model_dump(mode='json'),ids=ids,error=None)
    outcome=aggregate([row('combined',['fsld:1']),row('role-only',[]),row('role-only',[])],samples,{},'proxy')
    metric=outcome['D']['all']['1']['fields']['role']
    assert metric['query_macro_slot_compliance']==1/3
    assert metric['category_macro_slot_compliance']==.5


def test_c_never_uses_estimated_bpm_for_requested_bpm():
    q=Query(bpm={'target':120.})
    labels=sample('fsld:1','bass',False).memberships[0]
    descriptor=N(estimated_bpm=N(value=120.))
    assert observe(q,'bpm',labels,descriptor)=='passed'
    assert observe(q,'bpm',labels,descriptor,annotated_only=True)=='missing'
    original=q.model_dump(mode='json')
    assert measurements(dict(configuration='C',original_query=original,ids=['fsld:1']),{'fsld:1':N(memberships=[labels])},{'fsld:1':descriptor},'proxy',1)['bpm']['missing']==1


def test_joint_missing_and_unknown_annotations_are_separate():
    samples={'fsld:1':sample('fsld:1','bass',False)}
    row=dict(configuration='D',original_query=Query(role='bass',key='C').model_dump(mode='json'),ids=['fsld:1'])
    metric=measurements(row,samples,{},'proxy',5)
    assert metric['role']['passes']==1 and metric['role']['eligible']==0
    assert metric['key']['missing']==1 and metric['joint']['passes']==0
    assert metric['joint']['missing']==1
