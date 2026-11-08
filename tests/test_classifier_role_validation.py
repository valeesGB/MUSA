"""Real-valued role thresholds, cluster uncertainty and data leakage safeguards."""
import copy
import pytest
from scripts import validate_classifier_roles as v


def fixture():
    rows=[dict(id=str(i),group='group'+str(i),role='keys' if i<2 else 'lead',labels={'keys':int(i<2)}) for i in range(4)]
    ps={str(i):dict(scores=[s],error=None) for i,s in enumerate([2.4,1.8,1.2,.4])}
    return rows,ps


def test_fit_searches_above_one_and_never_reads_heldout():
    rows,ps=fixture()
    t=v.fit_threshold(rows,ps,'keys',0,9)
    assert t==1.8
    m=v.measure(rows,ps,'keys',0,t)
    assert m['precision']==m['recall']==1
    assert v.fit_threshold(rows[:2],{r['id']:ps[r['id']] for r in rows[:2]},'keys',0,9) is None


def test_group_bootstrap_not_misled_by_replicating_correlated_clips():
    rows,ps=fixture()
    first=v.cluster_intervals(rows,ps,'keys',0,1.8,draws=500,seed=7)
    duplicated=copy.deepcopy(rows)
    for row in rows:
        r=copy.deepcopy(row);r['id']='copy'+row['id'];duplicated.append(r);ps[r['id']]=copy.deepcopy(ps[row['id']])
    second=v.cluster_intervals(duplicated,ps,'keys',0,1.8,draws=500,seed=7)
    assert first==second
    assert first['precision_lower_adjusted']==0  # Too few groups; some draws have no positives.
    assert first['undefined_precision_draws']>0


@pytest.mark.parametrize('key',['id','group','sha256'])
def test_split_rejects_related_reference_leakage(key):
    refs={s:[dict(id=s,group=s,sha256=s)] for s in ['development','heldout']}
    v.check_split(refs)
    refs['heldout'][0][key]='development'
    with pytest.raises(ValueError,match='overlap'):v.check_split(refs)


def test_argmax_is_separate_with_failure_abstention():
    rows=[dict(id='a',role='keys'),dict(id='b',role='lead')]
    ps={'a':dict(scores=[2.,3.],error=None),'b':dict(scores=None,error='failed')}
    r=v.argmax_diagnostic(rows,ps,['keys','lead'])
    assert r['confusion']['keys']['lead']==1
    assert r['confusion']['lead']['failure']==1
    assert r['accuracy']==0 and not r['production_rule']


def test_native_failure_is_retained_without_poisoning_subsequent_predictions():
    calls=[]
    def factory():
        state={'poisoned':False};calls.append(state)
        def predict(path):
            if path=='short':state['poisoned']=True
            if state['poisoned']:raise RuntimeError('poisoned native graph')
            return [7.]
        return ['x'],lambda p:p,predict,state
    model=v.RecoveringModel(factory)
    with pytest.raises(RuntimeError):model('short')
    assert len(calls)==1  # The failed sample is not retried or silently replaced.
    assert model('normal')==[7.]
    assert len(calls)==2 and model.reinitializations==1
