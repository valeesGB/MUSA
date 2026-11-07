"""Full-inventory FIGMA cache and deterministic ranking contracts."""
import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

from musa.retrieval.figma import extract, rank, vectors


def unit():
    v=np.zeros((1,512),np.float32);v[0,0]=1;return v


def test_canonical_ties_and_full_search():
    matrix=np.repeat(unit(),3,axis=0)
    assert rank(matrix,['fsld:3','fsld:1','fsld:2'],unit(),2)==[('fsld:1',1.),('fsld:2',1.)]
    with pytest.raises(ValueError):rank(matrix,['a','a','b'],unit())


def test_invalid_vectors():
    for v in (np.zeros((1,512)),np.ones((1,511)),np.full((1,512),np.nan)):
        with pytest.raises(ValueError):vectors(v)


class Sample:
    def __init__(self,sid,path,sha):
        self.sample_id=sid;self.audio_sha256=sha
        self.memberships=[SimpleNamespace(catalog='full',audio_path=path)]
    def model_dump(self,**kwargs):
        return dict(id=self.sample_id,path=self.memberships[0].audio_path,sha=self.audio_sha256)


class Encoder:
    identity={'frozen':'test'}
    def __init__(self):self.calls=0
    def audio(self,raw):self.calls+=1;return unit()


def test_interruption_resume_and_tamper(tmp_path):
    samples=[]
    for i in range(2):
        raw=str(i).encode();(tmp_path/str(i)).write_bytes(raw)
        samples.append(Sample(str(i),str(i),hashlib.sha256(raw).hexdigest()))
    enc=Encoder();out=tmp_path/'out'
    assert not extract(samples,out,tmp_path,enc,max_new=1)['complete']
    assert extract(samples,out,tmp_path,enc)['complete']
    assert enc.calls==2
    assert extract(samples,out,tmp_path,enc)['cache_hits']==2
    entry=next((out/'cache').glob('*.npy'));entry.write_bytes(b'bad')
    with pytest.raises(ValueError,match='integrity'):extract(samples,out,tmp_path,enc)


def test_source_change_and_stale_identity(tmp_path):
    (tmp_path/'a').write_bytes(b'a')
    s=Sample('a','a',hashlib.sha256(b'a').hexdigest());enc=Encoder()
    extract([s],tmp_path/'out',tmp_path,enc)
    (tmp_path/'a').write_bytes(b'b')
    with pytest.raises(ValueError,match='source hash'):extract([s],tmp_path/'out',tmp_path,enc)
    enc.identity={'frozen':'changed'}
    with pytest.raises(ValueError,match='stale'):extract([s],tmp_path/'out',tmp_path,enc)


def test_failed_row_is_explicit_and_retried(tmp_path):
    (tmp_path/'a').write_bytes(b'a')
    s=Sample('a','a',hashlib.sha256(b'a').hexdigest())
    class Failing(Encoder):
        def audio(self,raw):raise RuntimeError('transient device failure')
    out=tmp_path/'out'
    first=extract([s],out,tmp_path,Failing())
    assert not first['complete'] and first['shape']==[0,512]
    assert first['failures'][0]['sample_id']=='a'
    second=extract([s],out,tmp_path,Encoder())
    assert second['complete'] and second['shape']==[1,512]
    assert json.loads((out/'failures.json').read_text())==[]
