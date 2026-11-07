import json
from pathlib import Path
import re
import runpy
import wave

import pytest

from musa.judging.contracts import digest
from musa.judging.runner import atomic_json
from musa.judging.simple import (SimpleRequest,SimpleResponse,SimpleRunner,build_simple_config,
    prepare_simple_plan,load_simple_protocol,restore_request,request_key,model_prompt,
    parse_response,response_pattern,summarize_simple,validate_simple_plan,select_units)
from musa.judging.study import sealed
from musa.judging.simple_verify import verify_artifact
from musa.judging.protocol import sha256_file

ROOT=Path('benchmarks/judges/simple-v2.0')


@pytest.fixture
def simple(tmp_path):
    pool=tmp_path/'pool';pool.mkdir();entries=[];audio={};queries=load_simple_protocol(ROOT)['development_queries']
    for i in range(15):
        name=f'{i}.wav'
        with wave.open(str(pool/name),'wb') as f:
            f.setparams((1,2,16000,160,'NONE','none'));f.writeframes((i+1).to_bytes(2,'little')*160)
        audio[name]=sha256_file(pool/name)
        entries.append(dict(split='development',query_id=queries[i%5],query={'text':'Warm bass sound','language':'en'},candidate_id=f'c{i}',audio_ref=name,audio_sha256=audio[name]))
    atomic_json(pool/'pool.json',{'candidates':entries});atomic_json(pool/'private-map.json',{'slots':[]})
    atomic_json(pool/'manifest.json',dict(audio=audio,artifacts={n:sha256_file(pool/n) for n in ('pool.json','private-map.json')}))
    config=build_simple_config('qwen',ROOT);base=tmp_path/'run';plan=prepare_simple_plan(pool,ROOT,config,base,tmp_path/'fixtures')
    return pool,base,config,plan


class AudioGrounded:
    calls=0
    def generate_audio(self,prompt,paths,config,*,response_regex):
        import numpy as np
        import soundfile as sf
        assert len(paths)==1 and 'candidate_id' not in prompt and 'sd-' not in prompt
        self.calls+=1;audio,_=sf.read(paths[0]);zero=np.mean(np.abs(audio)<1e-7)
        text=json.loads(prompt.split('DESCRIPTION JSON:\n')[1])['text']
        if zero==1:label='no_match'
        elif text in ('A continuous steady tone without silent gaps.','Regular brief sound pulses separated by silence.'):
            continuous=zero<.2;wanted='without silent gaps' in text
            label='strong_match' if continuous==wanted else 'no_match'
        else:label='partial_match'
        raw=json.dumps(dict(label=label,evidence='Audible content assessed'),separators=(',',':'))
        assert re.fullmatch(response_regex,raw)
        return raw,dict(provider_attempted=True,input_tokens=10,output_tokens=5,generation_seconds=.01,load_seconds=0.)


def execute(base,config,plan,runtime):
    runner=SimpleRunner(base/'runs',sleep=lambda _:None)
    for item in plan['items']:
        if item['execution']:runner.run(restore_request(item['execution']),config,runtime)


def test_deterministic_complete_selection_and_native_input(simple,tmp_path):
    pool,base,c,p=simple
    assert prepare_simple_plan(pool,ROOT,c,base,tmp_path/'fixtures')==p
    assert len(p['items'])==84 and len([i for i in p['items'] if i['execution']])==62
    assert len(set(e['query_id'] for e in select_units(p['inventory'],20261106)))==5
    assert select_units(p['inventory'][::-1],20261106)==select_units(p['inventory'],20261106)
    keys=[request_key(restore_request(i['execution']),c) for i in p['items'] if i['execution']]
    assert len(keys)==len(set(keys))
    assert p['final_authorized'] is False
    originals={i['unit_id']:i for i in p['items'] if i['control']=='ordinary'}
    for i in p['items']:
        if i['control'] not in ('repeat','identity'):continue
        r=restore_request(i['execution']);a=restore_request(originals[i['reference']]['execution'])
        assert model_prompt(r,c)==model_prompt(a,c)
        assert r.audio_asset.processed_audio_sha256==a.audio_asset.processed_audio_sha256
        assert request_key(r,c)!=request_key(a,c)


def test_strict_labels_evidence_and_duplicate_rejection():
    for bad in ['{"label":"yes","evidence":"heard"}','{"label":"no_match","evidence":""}',
                '{"label":"no_match","label":"strong_match","evidence":"heard"}',
                '{"label":"no_match","evidence":"heard","score":1}',
                '```json\n{"label":"no_match","evidence":"heard"}\n```']:
        with pytest.raises(ValueError):parse_response(bad)
    with pytest.raises(ValueError):SimpleResponse(label='no_match',evidence=' '.join(['word']*21))
    for label in ('no_match','partial_match','strong_match','insufficient_evidence'):
        assert re.fullmatch(response_pattern(),json.dumps(dict(label=label,evidence='Brief sound'),separators=(',',':')))


def test_saved_raw_independent_recount_export_and_resume(simple):
    _,base,c,p=simple;r=AudioGrounded();execute(base,c,p,r)
    assert r.calls==62
    first=summarize_simple(p,c,base/'runs');assert first['diagnostic_decision']=='diagnostic-pass'
    assert first['final_authorized'] is False and first['semantic_validity']=='unvalidated'
    before={f.name:f.read_bytes() for f in (base/'runs').glob('*.json')};execute(base,c,p,r)
    assert r.calls==62 and before=={f.name:f.read_bytes() for f in (base/'runs').glob('*.json')}
    assert summarize_simple(p,c,base/'runs')==first
    atomic_json(base/'plan.json',p);atomic_json(base/'config.json',c.model_dump(mode='json'));atomic_json(base/'summary.json',first)
    export=runpy.run_path('scripts/simple_judges.py')['export'];out=base/'public.json';export(base,out)
    checked=verify_artifact(out);assert checked['raw_responses_checked']==62 and checked['gates_recomputed']==9
    b=json.loads(out.read_text());m=next(iter(b['manifests'].values()))['manifest']
    m['attempts'][-1]['response']['label']='strong_match' if m['attempts'][-1]['response']['label']!='strong_match' else 'no_match'
    m.update(sealed({k:v for k,v in m.items() if k!='sha256'}));b=sealed({k:v for k,v in b.items() if k!='sha256'});atomic_json(out,b)
    with pytest.raises((AssertionError,ValueError)):verify_artifact(out)


@pytest.mark.parametrize('label',['no_match','strong_match','partial_match','insufficient_evidence','query_only'])
def test_constant_or_query_only_predictions_cannot_pass(simple,label):
    _,base,c,p=simple
    class Constant:
        def generate_audio(self,prompt,*args,**kwargs):
            chosen=('strong_match' if 'without silent gaps' in prompt.split('DESCRIPTION JSON:\n')[1] else 'no_match') if label=='query_only' else label
            return json.dumps(dict(label=chosen,evidence='Synthetic constant test')),{'provider_attempted':True}
    execute(base,c,p,Constant());s=summarize_simple(p,c,base/'runs')
    assert s['diagnostic_decision']=='diagnostic-fail'
    assert not s['metrics']['synthetic_positive']['passed'] or not s['metrics']['synthetic_negative']['passed']


def test_invalid_asset_and_cached_input_tamper_block_provider(simple):
    _,base,c,p=simple;req=restore_request(p['items'][0]['execution']);r=AudioGrounded();runner=SimpleRunner(base/'runs',sleep=lambda _:None)
    runner.run(req,c,r);assert r.calls==1
    Path(req.audio_asset.path).write_bytes(b'changed')
    with pytest.raises(ValueError,match='cached input'):runner.run(req,c,r)
    missing=req.model_copy(update={'request_id':'new-request'})
    m=runner.run(missing,c,r);assert m['state']=='failed' and m['attempts'][-1]['error']['code']=='input_error' and r.calls==1


def test_interrupt_and_bounded_timeout_keep_raw_attempts(simple):
    _,base,c,p=simple;req=restore_request(p['items'][0]['execution']);runner=SimpleRunner(base/'runs',sleep=lambda _:None)
    class Interrupted:
        def generate_audio(self,*args,**kwargs):raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):runner.run(req,c,Interrupted())
    m=runner.run(req,c,AudioGrounded());assert len(m['attempts'])==2 and m['attempts'][0]['usage']['provider_attempted'] is None
    req=req.model_copy(update={'request_id':'timeout-request'})
    class Timeout:
        def generate_audio(self,*args,**kwargs):return 'unfinished',dict(provider_attempted=True,timeout_exceeded=True)
    m=runner.run(req,c,Timeout());assert m['state']=='failed' and len(m['attempts'])==3
    assert all(a['raw_response']=='unfinished' for a in m['attempts'])
    s=summarize_simple(p,c,base/'runs');assert s['diagnostic_decision']=='pending'  # Other scheduled work is missing.


def test_final_split_protocol_and_fixture_tampering_rejected(simple):
    _,base,c,p=simple;value=dict(p['items'][0]['execution'],split='final')
    with pytest.raises(ValueError):SimpleRequest.model_validate(value)
    bad=sealed(dict({k:v for k,v in p.items() if k!='sha256'},split='final'))
    with pytest.raises(ValueError,match='final'):validate_simple_plan(bad,c)
    bad=json.loads(json.dumps(p));bad['protocol']['thresholds']['coverage'][0]=0
    bad=sealed({k:v for k,v in bad.items() if k!='sha256'})
    with pytest.raises(ValueError,match='embedded protocol'):validate_simple_plan(bad,c)
    s=summarize_simple(p,c,base/'runs');atomic_json(base/'pending.json',s)
    assert s['diagnostic_decision']=='pending' and s['label_distribution']=={'missing_or_error':12}


def test_unavailable_resources_are_pending_and_fixtures_are_immutable(simple):
    pool,base,c,p=simple
    class Unavailable:
        def generate_audio(self,*args,**kwargs):raise OSError('missing resource')
    execute(base,c,p,Unavailable());s=summarize_simple(p,c,base/'runs')
    assert s['diagnostic_decision']=='pending' and len(s['unavailable'])==62
    assert s['provider_attempts']==0 and s['final_authorized'] is False
    fixture_root=Path(next(i['fixture_path'] for i in p['items'] if i['control']=='corrupt_input')).parent
    (fixture_root/'tone-0.wav').write_bytes(b'changed')
    with pytest.raises(ValueError,match='fixture bytes'):
        prepare_simple_plan(pool,ROOT,c,base,fixture_root)


def test_control_final_id_and_crossed_query_tampering_rejected(simple):
    _,_,c,p=simple
    bad=json.loads(json.dumps(p));item=next(i for i in bad['items'] if i['control']=='identity');item['execution']['query_id']='final-query'
    with pytest.raises(ValueError,match='final leakage'):validate_simple_plan(sealed({k:v for k,v in bad.items() if k!='sha256'}),c)
    bad=json.loads(json.dumps(p));item=next(i for i in bad['items'] if i['control']=='synthetic_negative');item['execution']['query_text']='Unrelated changed reference'
    with pytest.raises(ValueError,match='crossed'):validate_simple_plan(sealed({k:v for k,v in bad.items() if k!='sha256'}),c)
