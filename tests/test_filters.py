"""Constraint semantics, complete diagnostics and artifact identity boundaries."""
import pytest
from pydantic import ValidationError
from musa.retrieval.contracts import Descriptors, Membership, Provenance, Query, Sample
from musa.retrieval.filters import filter_candidates


def sample(i=1, bpm=120., key='Dm', role='bass', catalog='proxy'):
    p = dict(source='annotation', reference='fixture', row=0, transformation='unchanged', evaluation_eligible=False)
    m = Membership(sample_id=f'fsld:{i}', catalog=catalog, row=0, legacy_id=str(i),
                   audio_path=f'{i}.wav', bpm=bpm, key=key, role=role, text_tags='',
                   labels={f: Provenance(**p) for f in ('role','bpm','key')})
    return Sample(sample_id=f'fsld:{i}', source_sound_id=i, audio_sha256='a'*64, memberships=[m])


def desc(i=1, bpm=60., lfer=.5, centroid=100., rms=2.):
    p = dict(source='extractor', reference='fixture', row=0, transformation='estimated')
    return Descriptors(sample_id=f'fsld:{i}', audio_sha256='a'*64, **{
        f: dict(value=v, provenance=p, failure_reason='silence' if v is None else None)
        for f,v in [('estimated_bpm',bpm),('lfer',lfer),('spectral_centroid_hz',centroid),('rms_mean',rms)]})


def run(q, samples=None, descriptors=()):
    return filter_candidates(Query(**q), samples or [sample()], catalog='proxy', descriptors=descriptors)


@pytest.mark.parametrize('bpm,ok', [(96.,True),(104.,True),(95.999,False),(104.001,False)])
def test_inclusive_tempo(bpm,ok):
    outcome = run({'bpm':{'target':100.}}, [sample(bpm=bpm)])
    assert bool(outcome.eligible) == ok
    assert outcome.diagnostics[0].passed == int(ok)


def test_annotated_first_then_explicit_half_double_and_failure():
    q = {'bpm':{'target':120.,'tolerance':0.}}
    o = run(q, descriptors=[desc(bpm=60.)]).eligible[0].observations[0]
    assert (o.value,o.source,o.tempo_multiplier) == (120.,'annotated',1.)
    assert not run(q,[sample(bpm=90.)],[desc(bpm=120.)]).eligible
    s = [sample(bpm=None)]
    assert not run(q,s,[desc()]).eligible
    q['bpm']['half_double'] = True
    o = run(q,s,[desc()]).eligible[0].observations[0]
    assert (o.source,o.tempo_multiplier) == ('estimated',2.)
    assert run(q,s,[desc(bpm=240.)]).eligible[0].observations[0].tempo_multiplier == .5
    missing = run(q,s,[desc(bpm=None)]).candidates[0].observations[0]
    assert (missing.status,missing.reason) == ('missing','silence')
    assert run({'bpm':{'target':120.,'tolerance':1.,'half_double':True}}).eligible[0].observations[0].tempo_multiplier == 1.


@pytest.mark.parametrize('field,value', [('lfer',.5),('spectral_centroid_hz',100.),('rms_mean',2.)])
def test_acoustic_bounds(field,value):
    assert run({field:{'lower':value,'upper':value}},descriptors=[desc()]).eligible
    assert not run({field:{'lower':value+.001}},descriptors=[desc()]).eligible
    assert not run({field:{'upper':value-.001}},descriptors=[desc()]).eligible
    assert run({field:{'lower':0.}},descriptors=[desc(lfer=0.,centroid=0.,rms=0.)]).eligible
    assert run({field:{'upper':value}}).diagnostics[0].missing == 1


def test_catalog_selection_key_exact_missing_and_full_diagnostics():
    s = sample(key=' c#M ')
    s.memberships.append(sample(role='lead',catalog='full').memberships[0])
    assert run({'key':'C#m'},[s]).eligible
    assert not run({'key':'Dbm'},[s]).eligible
    assert not run({'role':'lead'},[s]).eligible
    assert filter_candidates(Query(role='lead'),[s],catalog='full').eligible
    outcome = run({'role':'drums','key':'Dm','lfer':{'lower':.2}},[sample(key=None)])
    assert [(d.field,d.passed,d.failed,d.missing) for d in outcome.diagnostics] == [
        ('role',0,1,0),('key',0,0,1),('lfer',0,0,1)]
    assert not outcome.eligible
    assert run({'text':'sound'},[sample(key=None,bpm=None)]).eligible


def test_deterministic_order_no_truncation_and_empty_universe():
    outcome = run({'role':'bass','top_k':1},[sample(2),sample(10),sample(1)])
    assert [c.sample_id for c in outcome.eligible] == ['fsld:1','fsld:10','fsld:2']
    assert outcome.candidate_count == 3
    o = filter_candidates(Query(role='bass'),[],catalog='proxy')
    assert o.candidate_count == 0 and o.diagnostics[0].passed == 0
    assert filter_candidates(Query(role='bass'),[sample(catalog='full')],catalog='proxy').candidate_count == 0


@pytest.mark.parametrize('q',[{'bpm':{'target':0.}}, {'bpm':{'target':120.,'half_double':'yes'}},
    {'lfer':{'lower':1.1}}, {'rms_mean':{'upper':-1.}}, {'key':'H'},
    {'spectral_centroid_hz':{'lower':float('nan')}}, {'lfer':{'lower':.6,'upper':.5}},
    {'bpm':{'target':True}}, {'rms_mean':{'lower':'1'}}])
def test_invalid_queries(q):
    with pytest.raises(ValidationError): run(q)


def test_identity_and_mutated_input_rejected():
    s = sample()
    d = desc()
    for samples,descriptors,error in [([s,s],[],'duplicate sample'),([s],[d,d],'duplicate descriptor'),
                                      ([s],[desc(2)],'unknown descriptor')]:
        with pytest.raises(ValueError,match=error): run({'role':'bass'},samples,descriptors)
    d.audio_sha256 = 'b'*64
    with pytest.raises(ValueError,match='hash mismatch'): run({'role':'bass'},[s],[d])
    s.memberships[0].bpm = -1.
    with pytest.raises(ValidationError): run({'role':'bass'},[s])
    with pytest.raises(ValueError,match='catalog'): filter_candidates(Query(role='bass'),[],catalog='other')
