import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import soundfile as sf

from musa.judging.pools import audit_suite,build_pools,inspect_audio


def fixture(tmp_path):
    raw=io.BytesIO(); sf.write(raw,np.zeros(1600),16000,format='WAV',subtype='PCM_16')
    audio=raw.getvalue(); (tmp_path/'sound.wav').write_bytes(audio)
    digest=hashlib.sha256(audio).hexdigest()
    sample=SimpleNamespace(audio_sha256=digest,memberships=[SimpleNamespace(catalog='full',audio_path='sound.wav')])
    suite={'queries':[{'id':q,'category':'c','query':{'text':'drum loop','language':'en','top_k':5}} for q in ('dev','pilot','final')]}
    protocol={'systems':['A','B','D'],'top_k':5,'seed':1,'splits':{'development':['dev'],'pilot':['pilot'],'final':['final']}}
    outcomes={(q,s):{'ids':['a','twin'] if s!='D' else []} for q in ('dev','pilot','final') for s in ('A','B','D')}
    return suite,protocol,outcomes,{'a':sample,'twin':sample}


def test_dedup_quarantine_empty_and_reproducible(tmp_path):
    args=fixture(tmp_path)
    for name in ('one','two'):
        summary=build_pools(*args,tmp_path,tmp_path/name,{'frozen':True})
    assert summary['ranked_slots']==45
    assert summary['unique_ready_units']==1
    assert summary['slot_status_counts']=={'ready':4,'empty':33,'withheld_split_overlap':8}
    one=tmp_path/'one';two=tmp_path/'two'
    assert {str(p.relative_to(one)):p.read_bytes() for p in one.rglob('*') if p.is_file()}=={str(p.relative_to(two)):p.read_bytes() for p in two.rglob('*') if p.is_file()}
    public=json.loads((one/'pool.json').read_text())
    entry=public['candidates'][0]
    assert set(entry)=={'candidate_id','query_id','split','query','audio_ref','audio_sha256'}
    assert 'sound' not in entry['audio_ref']
    private=json.loads((one/'private-map.json').read_text())
    assert {x['sample_id'] for x in private['slots'] if x['status']=='ready'}=={'a','twin'}
    assert summary['human']['matched_units']==0


def test_missing_corrupt_hash_and_duration(tmp_path):
    assert inspect_audio(tmp_path/'missing.wav','a'*64)[0]['status']=='missing_audio'
    (tmp_path/'bad.wav').write_bytes(b'bad')
    assert inspect_audio(tmp_path/'bad.wav',hashlib.sha256(b'bad').hexdigest())[0]['status']=='corrupt_audio'
    fixture(tmp_path)
    assert inspect_audio(tmp_path/'sound.wav','0'*64)[0]['reason']=='source_hash_mismatch'
    sf.write(tmp_path/'long.wav',np.zeros(16000*31),16000)
    sha=hashlib.sha256((tmp_path/'long.wav').read_bytes()).hexdigest()
    details,_=inspect_audio(tmp_path/'long.wav',sha)
    assert details['status']=='input_limit' and details['duration_seconds']==31


def test_failed_retrieval_full_slots_and_partition(tmp_path):
    suite,protocol,outcomes,samples=fixture(tmp_path)
    outcomes['dev','A']={'ids':[],'error':'controlled'}
    summary=build_pools(suite,protocol,outcomes,samples,tmp_path,tmp_path/'out',{})
    assert summary['slot_status_counts']['failed_retrieval']==5
    protocol['splits']['pilot']=['dev']
    with pytest.raises(ValueError,match='partition'):
        audit_suite(suite,protocol)
