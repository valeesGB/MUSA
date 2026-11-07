import json
from pathlib import Path
import runpy
import subprocess
import sys
import wave

import pytest

from musa.judging.benchmark import (BenchmarkRequest,worker_config,prepare_benchmark,
    validate_benchmark,aggregate_slots,summarize_benchmark)
from musa.judging.benchmark_verify import verify_artifact
from musa.judging.contracts import digest
from musa.judging.moss import MossRuntime
from musa.judging.protocol import sha256_file
from musa.judging.runner import atomic_json
from musa.judging.simple import SimpleRunner,load_simple_protocol,restore_request,model_prompt
from musa.judging.study import sealed

ROOT=Path('benchmarks/judges/simple-v2.1')


@pytest.fixture
def benchmark(tmp_path):
    pool=tmp_path/'pool';pool.mkdir();p=load_simple_protocol(ROOT);entries=[];slots=[];audio={}
    for qi,(q,split) in enumerate(sorted(p['benchmark']['query_splits'].items())):
        candidates=[]
        for j in range(2):
            name=f'{qi}-{j}.wav'
            with wave.open(str(pool/name),'wb') as f:
                f.setparams((1,2,16000,160,'NONE','none'));f.writeframes((2*qi+j+1).to_bytes(2,'little')*160)
            h=sha256_file(pool/name);audio[name]=h;cid=f'c-{qi}-{j}';candidates.append((cid,h))
            entries.append(dict(query_id=q,split=split,candidate_id=cid,audio_ref=name,audio_sha256=h,query={'text':'Benchmark sound'}))
        for system in ['A','B','D']:
            for rank in range(1,6):
                chosen=0 if system=='A' else 1 if system=='B' else 0 if rank<=2 else 1
                cid,h=candidates[chosen];status='empty' if system=='B' and rank==4 else 'input_limit' if system=='D' and rank==5 else 'ready'
                slots.append(dict(query_id=q,split=split,system=system,rank=rank,status=status,candidate_id=cid if status=='ready' else None,audio_sha256=h if status=='ready' else None))
    atomic_json(pool/'pool.json',{'candidates':entries});atomic_json(pool/'private-map.json',{'slots':slots})
    atomic_json(pool/'manifest.json',dict(audio=audio,artifacts={n:sha256_file(pool/n) for n in ['pool.json','private-map.json']}))
    base=tmp_path/'benchmark';plan,configs=prepare_benchmark(pool,ROOT,base)
    return pool,base,plan,configs


class FakeMoss:
    def __init__(self,device,flip=False):self.device=device;self.calls=0;self.flip=flip
    def generate_audio(self,prompt,paths,config,*,response_regex):
        import soundfile as sf
        assert '"system"' not in prompt and 'bm-' not in prompt and len(paths)==1
        self.calls+=1;samples,_=sf.read(paths[0]);odd=int(round(samples.mean()*32768))%2
        label='strong_match' if odd else 'partial_match'
        if self.flip:label='no_match'
        return json.dumps(dict(label=label,evidence='Synthetic test only')),dict(provider_attempted=True,device=self.device,device_name='fake',input_tokens=10,output_tokens=5,peak_vram_bytes=1,generation_seconds=.1,load_seconds=0.)


def execute(base,plan,configs,flip=False):
    runtimes={d:FakeMoss(d) for d in plan['devices']}
    for item in plan['items']:
        d=item['device'];runner=SimpleRunner(base/'workers'/d.replace(':','-')/'runs',sleep=lambda _:None,request_type=BenchmarkRequest)
        runtime=FakeMoss(d,True) if flip and item['control']=='cross_device' else runtimes[d]
        runner.run(restore_request(item['execution'],BenchmarkRequest),configs[d],runtime)
    return runtimes


def test_device_bound_defaults_and_legacy_help():
    p=load_simple_protocol(ROOT);assert p['default_model']=='moss'
    a,b=worker_config(ROOT,'cuda:0'),worker_config(ROOT,'cuda:1')
    assert a.environment['gpu_devices']==[0] and b.environment['gpu_devices']==[1]
    assert a.model_id==b.model_id and a.model_revision==b.model_revision and digest(a.model_dump(mode='json'))!=digest(b.model_dump(mode='json'))
    r=MossRuntime('cuda:1')
    with pytest.raises(ValueError,match='resource/code identity'):r.generate_audio('text',[],a,response_regex='x')
    assert r.model is None
    with pytest.raises(ValueError):MossRuntime('cuda:2')
    out=subprocess.run([sys.executable,'scripts/run_judges.py','--help'],capture_output=True,text=True,check=True).stdout
    assert 'Default simple MOSS' in out
    legacy=subprocess.run([sys.executable,'scripts/run_judges.py','--legacy','--help'],capture_output=True,text=True,check=True).stdout
    assert '--go-receipt' in legacy
    explicit=subprocess.run([sys.executable,'scripts/run_judges.py','--plan=archived.json','--help'],capture_output=True,text=True,check=True).stdout
    assert '--go-receipt' in explicit


def test_all_slots_dedup_scheduling_and_scope(benchmark):
    pool,base,p,c=benchmark
    assert prepare_benchmark(pool,ROOT,base)==(p,c)
    assert len(p['slots'])==150 and len(p['items'])==30
    assert sum(i['control']=='ordinary' for i in p['items'])==20
    assert sum(i['control']=='cross_device' for i in p['items'])==10
    assert {i['device'] for i in p['items']}=={'cuda:0','cuda:1'}
    assert len([i for i in p['items'] if i['control']=='ordinary' and i['device']=='cuda:0'])==10
    originals={i['unit_id']:i for i in p['items'] if i['control']=='ordinary'}
    for i in p['items']:
        if i['control']!='cross_device':continue
        a=originals[i['reference']];r=restore_request(i['execution'],BenchmarkRequest);s=restore_request(a['execution'],BenchmarkRequest)
        assert i['device']!=a['device'] and model_prompt(r,c[i['device']])==model_prompt(s,c[a['device']])
    with pytest.raises(ValueError):prepare_benchmark(pool,ROOT,base,devices=('cuda:0','cuda:0'))
    with pytest.raises(ValueError):BenchmarkRequest.model_validate(dict(p['items'][0]['execution'],split='final'))


def test_ranked_aggregation_exclusions_ties_and_partial_rule():
    slots=[dict(query_id='q',system=s,rank=rank,status='ready',unit_id=f'{s}{rank}') for s in ['A','B','D'] for rank in range(1,6)]
    labels={f'{s}{rank}':'no_match' for s in ['A','B','D'] for rank in range(1,6)}
    labels.update(A1='strong_match',B1='strong_match',B2='partial_match')
    r=aggregate_slots(slots,labels);assert r['winners']==['B'] and r['totals']['B']['ranked_slots']==5
    labels['A2']='partial_match';assert aggregate_slots(slots,labels)['winners']==['A','B']
    labels.clear();assert aggregate_slots(slots,labels)['winners']==['A','B','D']
    slots[0].update(status='input_limit',unit_id=None)
    r=aggregate_slots(slots,{});assert r['totals']['A']['ranked_slots']==5 and r['totals']['A']['unassessed']==5 and r['totals']['A']['source_input_limit']==1


def test_saved_preference_resume_independent_export_and_tamper(benchmark):
    _,base,p,c=benchmark;runtimes=execute(base,p,c)
    s=summarize_benchmark(p,c,base);assert s['status']=='complete-exploratory' and s['model_preference']==['A']
    assert s['cross_device_consistency']['numerator']==10
    assert s['aggregate']['totals']['B']['unassessed']==10
    assert s['aggregate']['totals']['A']['strong_match']==50
    before={str(f):f.read_bytes() for f in (base/'workers').glob('*/runs/*.json')};again=execute(base,p,c)
    assert all(r.calls==0 for r in again.values()) and before=={str(f):f.read_bytes() for f in (base/'workers').glob('*/runs/*.json')}
    helper=runpy.run_path('scripts/benchmark_judges.py');out=base/'public.json';helper['export'](base,p,c,s,out)
    result=verify_artifact(out);assert result['raw_responses_checked']==30 and result['ranked_slots_recomputed']==150
    b=json.loads(out.read_text());b['summary']['model_preference']=['D'];b['summary']=sealed({k:v for k,v in b['summary'].items() if k!='sha256'});b=sealed({k:v for k,v in b.items() if k!='sha256'});atomic_json(out,b)
    with pytest.raises(AssertionError):verify_artifact(out)


def test_cross_device_instability_withholds_preference(benchmark):
    _,base,p,c=benchmark;execute(base,p,c,flip=True)
    s=summarize_benchmark(p,c,base);assert s['status']=='unstable-device-preference' and s['model_preference']==[]


def test_final_query_rank_and_metadata_tampering_rejected(benchmark):
    _,base,p,c=benchmark
    bad=json.loads(json.dumps(p));bad['allowed_queries'].append('listen-25');bad=sealed({k:v for k,v in bad.items() if k!='sha256'})
    with pytest.raises(ValueError,match='final scope'):validate_benchmark(bad,c)
    bad=json.loads(json.dumps(p));bad['slots'][0]['rank']=5;bad=sealed({k:v for k,v in bad.items() if k!='sha256'})
    with pytest.raises(ValueError,match='rank order'):validate_benchmark(bad,c)
    s=summarize_benchmark(p,c,base);assert s['status']=='pending' and not s['model_preference']
