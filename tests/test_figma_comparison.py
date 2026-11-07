"""Union ownership and final isolation without inference or human data."""
from copy import deepcopy
import pytest
from musa.judging.figma_comparison import union_slots, SYSTEMS


def fixture():
    splits={'listen-01':'development','listen-02':'pilot'}
    old=[];queries=[]
    for q,split in splits.items():
        for system in SYSTEMS[:3]:
            for rank in range(1,6):
                old.append(dict(query_id=q,split=split,system=system,rank=rank,status='ready',audio_sha256=f'{q}-{system}-{rank}'))
        queries.append(dict(query_id=q,split=split,slots=[dict(rank=i,audio_sha256=f'{q}-F-{i}') for i in range(1,6)]))
    return old,{'queries':queries},splits


def test_new_development_overlap_withholds_old_pilot():
    old,f,splits=fixture();f['queries'][0]['slots'][0]['audio_sha256']=old[15]['audio_sha256']
    before=deepcopy(old)
    slots=union_slots(old,f,splits)
    assert old==before
    overlap=[s for s in slots if s.get('audio_sha256')==old[15]['audio_sha256']]
    assert {s['split']:s['status'] for s in overlap}=={'development':'ready','pilot':'withheld_split_overlap'}
    assert len(slots)==40


def test_final_and_missing_rank_rejected():
    old,f,splits=fixture();f['queries'][0]['split']='final'
    with pytest.raises(ValueError,match='split'):union_slots(old,f,splits)
    old,f,splits=fixture();f['queries'][0]['slots'].pop()
    with pytest.raises(ValueError,match='coverage'):union_slots(old,f,splits)


def test_rank_tamper_rejected():
    old,f,splits=fixture();f['queries'][0]['slots'][0]['rank']=2
    with pytest.raises(ValueError,match='rank'):union_slots(old,f,splits)


def test_fresh_comparison_resume_blinding_and_independent_tamper(tmp_path):
    import json
    import runpy
    import wave
    from pathlib import Path
    from musa.judging.figma_comparison import prepare, summarize, validate
    from musa.judging.protocol import sha256_file
    from musa.judging.runner import atomic_json
    from musa.judging.study import sealed
    from musa.judging.benchmark import BenchmarkRequest
    from musa.judging.simple import SimpleRunner,restore_request,request_key,public_seal
    splits=json.loads(Path('benchmarks/judges/simple-v2.1/protocol.json').read_text())['benchmark']['query_splits']
    old=[];queries=[];inventory=[]
    for index,(q,split) in enumerate(splits.items()):
        path=tmp_path/(q+'.wav')
        with wave.open(str(path),'wb') as f:
            f.setparams((1,2,16000,160,'NONE','none'));f.writeframes((index+1).to_bytes(2,'little')*160)
        sha=sha256_file(path);inventory.append(dict(query_id=q,query_text='A sound.'))
        slots=[dict(rank=i,audio_sha256=sha,audio_path=str(path),sample_id=q+str(i)) for i in range(1,6)]
        for system in SYSTEMS[:3]:
            old.extend(dict(s,query_id=q,split=split,system=system,status='ready') for s in slots)
        queries.append(dict(query_id=q,split=split,text='A sound.',slots=slots))
    for name,value in [('old.json',{'slots':old}),('retrieval.json',{'queries':queries}),('plan.json',sealed(dict(protocol={'benchmark':{'query_splits':splits}},inventory=inventory)))]:atomic_json(tmp_path/name,value)
    base=tmp_path/'run';plan,configs=prepare(base,tmp_path/'retrieval.json',tmp_path/'old.json',tmp_path/'plan.json')
    assert len(plan['slots'])==200 and len(plan['items'])==20
    assert summarize(plan,configs,{})['status']=='pending'
    class Runtime:
        calls=0
        def generate_audio(self,prompt,paths,config,**kwargs):
            assert 'FIGMA' not in prompt and 'fc-' not in prompt and 'rank' not in prompt
            self.calls+=1
            return '{"label":"strong_match","evidence":"Test sound only"}',dict(provider_attempted=True,device=config.environment['device'],generation_seconds=.1)
    runtime=Runtime();manifests={}
    for item in plan['items']:
        d=item['device'];runner=SimpleRunner(base/d,request_type=BenchmarkRequest)
        req=restore_request(item['execution'],BenchmarkRequest)
        manifests[item['unit_id']]=runner.run(req,configs[d],runtime)
        runner.run(req,configs[d],runtime)
    assert runtime.calls==20
    summary=summarize(plan,configs,manifests)
    assert summary['status']=='complete-exploratory' and summary['cross_device']==[10,10]
    assert summary['preference']==SYSTEMS
    bundle=sealed(dict(plan=public_seal(plan),summary=summary,configs={d:c.model_dump(mode='json') for d,c in configs.items()},manifests={u:public_seal(m) for u,m in manifests.items()}))
    artifact=tmp_path/'public.json';atomic_json(artifact,bundle)
    independent=runpy.run_path('scripts/verify_figma_comparison.py')['verify']
    assert independent(artifact)['ranked_slots']==200
    bundle['summary']['aggregate']['totals']['FIGMA']['strong_match']=0
    bundle['summary']=sealed({k:v for k,v in bundle['summary'].items() if k!='sha256'})
    bundle=sealed({k:v for k,v in bundle.items() if k!='sha256'});atomic_json(artifact,bundle)
    with pytest.raises(AssertionError):independent(artifact)
    bad=deepcopy(plan);bad['slots'][0]['owner_split']='pilot';bad=sealed({k:v for k,v in bad.items() if k!='sha256'})
    with pytest.raises(ValueError,match='quarantine'):validate(bad,configs)
