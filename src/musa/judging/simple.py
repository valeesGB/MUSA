"""Separate single-audio categorical development diagnostics; never final judging."""
from __future__ import annotations

from collections import Counter,defaultdict
import fcntl
import json
import math
from pathlib import Path
import re
import struct
import time
from types import SimpleNamespace
from typing import Literal

from pydantic import Field,field_validator,model_validator

from .configuration import build_config
from .contracts import AudioAsset,Contract,OpaqueID,RunConfig,digest,text_sha256
from .protocol import load_protocol,sha256_file
from .runner import atomic_json,prepare_audio,verify_assets
from .structured import EVIDENCE,literal,alternatives
from .study import audit_pool,metric,sealed,verify_seal

LABELS=('no_match','partial_match','strong_match','insufficient_evidence')
KINDS=dict(ordinary=12,repeat=10,identity=10,silence=10,
           synthetic_positive=10,synthetic_negative=10,corrupt_input=2,leakage=20)


def sanitize_evidence(value):
    if isinstance(value,list):return [sanitize_evidence(v) for v in value]
    if isinstance(value,dict):return {k:sanitize_evidence(v) for k,v in value.items() if k not in ('path','fixture_path','protocol_dir')}
    return value


def public_seal(value):return sealed(sanitize_evidence({k:v for k,v in value.items() if k!='sha256'}))


class SimpleResponse(Contract):
    label:Literal['no_match','partial_match','strong_match','insufficient_evidence']
    evidence:str=Field(min_length=1)

    @field_validator('evidence')
    @classmethod
    def brief(cls,value):
        if not 1<=len(value.split())<=20:raise ValueError('expected 1..20 evidence words')
        return value


class SimpleRequest(Contract):
    schema_version:Literal['simple-relevance-v2.0']='simple-relevance-v2.0'
    split:Literal['development']='development'
    request_id:OpaqueID
    presentation_id:OpaqueID='0'
    query_id:OpaqueID
    candidate_id:OpaqueID
    query_text:str=Field(min_length=1,max_length=8000)
    audio_asset:AudioAsset

    @model_validator(mode='after')
    def bound_input(self):
        if not self.query_text.strip() or self.candidate_id!=self.audio_asset.candidate_id:
            raise ValueError('blank or mismatched single-audio request')
        return self


def parse_response(raw):
    def unique(pairs):
        out={}
        for key,value in pairs:
            if key in out:raise ValueError('duplicate JSON key')
            out[key]=value
        return out
    return SimpleResponse.model_validate(json.loads(raw,object_pairs_hook=unique))


def response_pattern():
    return r'\{"label":'+alternatives(*(literal(x) for x in LABELS))+r',"evidence":'+EVIDENCE+r'\}'


def model_prompt(request,config):
    # Explicit allowlist: opaque IDs, paths, membership and expected labels stay outside model input.
    return config.prompt+'\nDESCRIPTION JSON:\n'+json.dumps({'text':request.query_text},ensure_ascii=False,sort_keys=True)


def request_key(request,config):
    value=request.model_dump(mode='json');value['audio_asset'].pop('path',None)
    return digest(dict(request=value,config=config.model_dump(mode='json')))


def load_simple_protocol(root):
    root=Path(root);freeze=json.loads((root/'freeze.json').read_text())
    if set(freeze['files'])!={'protocol.json','prompt.txt'}:raise ValueError('unexpected simple bundle')
    for name,h in freeze['files'].items():
        if sha256_file(root/name)!=h:raise ValueError('simple protocol changed')
    p=json.loads((root/'protocol.json').read_text())
    if p['name'] not in ('musa-simple-relevance-v2.0','musa-simple-relevance-v2.1') or p['counts']!=KINDS or p['final_authorized'] is not False:
        raise ValueError('unsupported simple task or final authorization')
    if set(p['labels'])!=set(LABELS) or p['development_queries']!=load_protocol(Path(p['native_profiles']['qwen']))['splits']['development']:
        raise ValueError('simple labels or development split changed')
    return p


def build_simple_config(model,root,*,device=None):
    root=Path(root);p=load_simple_protocol(root)
    base=Path(p['native_profiles'][model]);device=device or ('cuda:0,1' if model=='qwen' else 'cuda:0')
    allowed=p.get('devices',{'qwen':['cuda:0,1'],'moss':['cuda:0']})
    if device not in allowed[model]:raise ValueError('device not supported by frozen protocol')
    c=build_config('local_audio',base,device=device)
    native_sha=c.protocol_sha256;prompt=(root/'prompt.txt').read_text()
    env=dict(c.environment,task_contract=p['name'],native_protocol_sha256=native_sha,
        execution_cli_sha256=sha256_file(Path(__file__).resolve().parents[3]/'scripts/simple_judges.py'))
    if model=='moss':env['gpu_devices']=[int(device.split(':')[1])]
    value=c.model_dump(mode='json');value.update(prompt=prompt,prompt_sha256=text_sha256(prompt),
        rubric_sha256=digest(p['labels']),protocol_sha256=sha256_file(root/'protocol.json'),environment=env)
    return RunConfig.model_validate(value)


def validate_simple_config(config,model,root):
    if config!=build_simple_config(model,root,device=config.environment['device']):raise ValueError('stale simple runtime/configuration')


def select_units(inventory,seed):
    if len(inventory)<12:raise ValueError('insufficient development inventory')
    def key(e):return digest([seed,'simple-development',e['query_id'],e['audio_sha256']])
    groups=defaultdict(list)
    for e in inventory:groups[e['query_id']].append(e)
    selected=[min(groups[q],key=key) for q in sorted(groups)]
    selected+=sorted((e for e in inventory if e not in selected),key=key)[:12-len(selected)]
    return sorted(selected,key=lambda e:(e['query_id'],e['audio_sha256']))


def _wav(samples):
    import numpy as np
    values=np.asarray(samples,dtype='<f4').copy()
    values[values==0]=0.0  # Match arithmetic-mean preprocessing's positive zero.
    pcm=values.tobytes()
    return b'RIFF'+struct.pack('<I',36+len(pcm))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,3,1,16000,64000,4,32)+b'data'+struct.pack('<I',len(pcm))+pcm


def fixtures(root,protocol):
    root=Path(root);root.mkdir(parents=True,exist_ok=True);path=root/'manifest.json'
    identity=digest(protocol['fixtures'])
    if path.exists():
        m=json.loads(path.read_text());verify_seal(m)
        if m['recipe_sha256']!=identity or m['generator_sha256']!=sha256_file(Path(__file__)):
            raise ValueError('different frozen fixtures')
        for name,h in m['files'].items():
            if sha256_file(root/name)!=h:raise ValueError('fixture bytes changed')
        return m
    import numpy as np
    p=protocol['fixtures'];n=p['sample_rate']*p['seconds'];files={};kinds={}
    def save(name,data,kind):
        dest=root/name
        if dest.exists() and dest.read_bytes()!=data:raise ValueError('refusing different fixture bytes')
        dest.write_bytes(data);files[name]=sha256_file(dest);kinds[name]=kind
    for i,f in enumerate(p['frequencies']):
        samples=[p['amplitude']*math.sin(2*math.pi*f*j/16000)*min(1,j/160,(n-1-j)/160) for j in range(n)]
        save(f'tone-{i}.wav',_wav(samples),'tone')
    for i,interval in enumerate(p['pulse_intervals']):
        samples=[]
        for j in range(n):
            phase=(j/16000)%interval
            samples.append(p['amplitude']*math.sin(2*math.pi*2000*phase)*math.exp(-phase*500) if phase<.01 else 0.)
        save(f'pulse-{i}.wav',_wav(samples),'pulse')
    save('silence.wav',_wav(np.zeros(n)),'silence')
    save('corrupt-0.wav',b'not a WAV','corrupt');save('corrupt-1.wav',b'RIFF\x00\x00','corrupt')
    m=sealed(dict(recipe_sha256=identity,generator_sha256=sha256_file(Path(__file__)),files=files,kinds=kinds))
    atomic_json(path,m);return m


def prepare_simple_plan(pool_dir,protocol_dir,config,output,fixture_dir):
    output=Path(output);output.mkdir(parents=True,exist_ok=True);p=load_simple_protocol(protocol_dir)
    if config.protocol_sha256!=sha256_file(Path(protocol_dir)/'protocol.json'):raise ValueError('protocol/config mismatch')
    pool=audit_pool(pool_dir);development=[e for e in pool['candidates'] if e['split']=='development']
    inventory=[dict(query_id=e['query_id'],candidate_id=e['candidate_id'],query_text=e['query']['text'],audio_sha256=e['audio_sha256']) for e in development if e['query'].get('text','').strip() and e['query'].get('language','en')=='en']
    inventory.sort(key=lambda e:(e['query_id'],e['audio_sha256']))
    if set(e['query_id'] for e in inventory)!=set(p['development_queries']):raise ValueError('development split mismatch')
    if len({(e['query_id'],e['audio_sha256']) for e in inventory})!=len(inventory):raise ValueError('duplicate inventory')
    selected=select_units(inventory,p['seed']);fm=fixtures(fixture_dir,p);items=[];original={}
    def add(kind,unit,req,reference=None):
        items.append(dict(control=kind,unit_id=unit,reference=reference,execution=req.model_dump(mode='json')))
    for e in selected:
        source=next(x for x in development if x['query_id']==e['query_id'] and x['audio_sha256']==e['audio_sha256'])
        unit='sd-'+digest([e['query_id'],e['audio_sha256']])[:24]
        asset=prepare_audio(e['candidate_id'],Path(pool_dir)/source['audio_ref'],e['audio_sha256'],output/'processed')
        if asset.status!='ready':raise ValueError('unavailable selected development audio')
        req=SimpleRequest(request_id=unit,query_id=e['query_id'],candidate_id=e['candidate_id'],query_text=e['query_text'],audio_asset=asset)
        add('ordinary',unit,req);original[unit]=req
    controls=sorted(original,key=lambda x:digest([p['seed'],'controls',x]))[:10]
    for unit in controls:
        req=original[unit];add('repeat',unit+'-repeat',req.model_copy(update={'presentation_id':'1'}),unit)
        alias='a-'+digest([unit,'alias'])[:24]
        add('identity',unit+'-identity',req.model_copy(update={'request_id':unit+'-identity','candidate_id':alias,'audio_asset':req.audio_asset.model_copy(update={'candidate_id':alias})}),unit)
        silent='z-'+digest([unit,'silence'])[:24]
        asset=prepare_audio(silent,Path(fixture_dir)/'silence.wav',fm['files']['silence.wav'],output/'processed')
        add('silence',unit+'-silence',req.model_copy(update={'request_id':unit+'-silence','candidate_id':silent,'audio_asset':asset}),unit)
    for name,kind in sorted(fm['kinds'].items()):
        if kind not in ('tone','pulse'):continue
        cid='f-'+digest([name])[:24];asset=prepare_audio(cid,Path(fixture_dir)/name,fm['files'][name],output/'processed')
        for control,description in [('synthetic_positive',kind),('synthetic_negative','pulse' if kind=='tone' else 'tone')]:
            unit=('sp-' if control=='synthetic_positive' else 'sn-')+digest([name])[:24]
            add(control,unit,SimpleRequest(request_id=unit,query_id='constructed-'+description,candidate_id=cid,query_text=p['fixtures']['descriptions'][description],audio_asset=asset))
    for i in range(2):items.append(dict(control='corrupt_input',unit_id=f'corrupt-{i}',execution=None,fixture_path=str((Path(fixture_dir)/f'corrupt-{i}.wav').resolve())))
    forbidden=['system','rank','membership','caption','expected_label','score','basename','audio_ref','catalog','retrieval_score']
    for i,key in enumerate(forbidden):
        for kind in ('reject','invariance'):items.append(dict(control='leakage',unit_id=f'leak-{kind}-{i}',execution=None,kind=kind,forbidden_key=key,reference=controls[i]))
    plan=sealed(dict(task=p['name'],split='development',final_authorized=False,protocol=p,protocol_text=(Path(protocol_dir)/'protocol.json').read_text(),protocol_sha256=config.protocol_sha256,config_sha256=digest(config.model_dump(mode='json')),pool_sha256=digest(pool),inventory=inventory,development_pool_units=len(development),selected_units=12,fixtures=fm,items=items))
    validate_simple_plan(plan,config);return plan


def restore_request(value,request_type=SimpleRequest):
    value=json.loads(json.dumps(value));a=value['audio_asset']
    if 'path' not in a:a['path']='analysis-only' if a['status']=='ready' else None
    return request_type.model_validate(value)


def validate_simple_plan(plan,config):
    verify_seal(plan)
    if plan['split']!='development' or plan['final_authorized'] is not False:raise ValueError('final split forbidden')
    if plan['config_sha256']!=digest(config.model_dump(mode='json')) or text_sha256(plan['protocol_text'])!=config.protocol_sha256:raise ValueError('plan/config changed')
    if json.loads(plan['protocol_text'])!=plan['protocol']:raise ValueError('embedded protocol changed')
    if Counter(i['control'] for i in plan['items'])!=KINDS:raise ValueError('incomplete simple controls')
    if len({i['unit_id'] for i in plan['items']})!=len(plan['items']):raise ValueError('duplicate control identity')
    selected=select_units(plan['inventory'],plan['protocol']['seed']);allowed={(e['query_id'],e['audio_sha256'],e['query_text']) for e in selected}
    keys=[];ordinary={};actual=set()
    for item in plan['items']:
        if not item['execution']:continue
        r=restore_request(item['execution']);keys.append(request_key(r,config))
        if item['control'] in ('ordinary','repeat','identity','silence') and r.query_id not in plan['protocol']['development_queries']:
            raise ValueError('development/final leakage')
        if item['control']=='ordinary':
            if (r.query_id,r.audio_asset.source_audio_sha256,r.query_text) not in allowed or r.query_id not in plan['protocol']['development_queries']:raise ValueError('development/final leakage')
            actual.add((r.query_id,r.audio_asset.source_audio_sha256,r.query_text))
            ordinary[item['unit_id']]=r
    if actual!=allowed:raise ValueError('deterministic selection changed')
    if len(keys)!=len(set(keys)):raise ValueError('simple presentation cache collision')
    for item in plan['items']:
        if item['control'] not in ('repeat','identity'):continue
        r=restore_request(item['execution']);base=ordinary[item['reference']]
        if r.query_id!=base.query_id or r.query_text!=base.query_text or r.audio_asset.processed_audio_sha256!=base.audio_asset.processed_audio_sha256 or r.audio_asset.source_audio_sha256!=base.audio_asset.source_audio_sha256:raise ValueError('control audio changed')
        if item['control']=='identity' and r.candidate_id==base.candidate_id:raise ValueError('identity IDs must differ')
    for item in plan['items']:
        if item['control']=='silence':
            r=restore_request(item['execution']);base=ordinary[item['reference']]
            if r.query_id!=base.query_id or r.query_text!=base.query_text or r.audio_asset.source_audio_sha256!=plan['fixtures']['files']['silence.wav'] or r.audio_asset.processed_audio_sha256!=r.audio_asset.source_audio_sha256:
                raise ValueError('silence control changed')
        if item['control'] not in ('synthetic_positive','synthetic_negative'):continue
        r=restore_request(item['execution'])
        names=[n for n,h in plan['fixtures']['files'].items() if h==r.audio_asset.source_audio_sha256]
        if len(names)!=1:raise ValueError('unknown constructed source')
        kind='tone' if names[0].startswith('tone-') else 'pulse' if names[0].startswith('pulse-') else None
        target=kind if item['control']=='synthetic_positive' else 'pulse' if kind=='tone' else 'tone'
        if kind is None or r.query_text!=plan['protocol']['fixtures']['descriptions'][target] or r.audio_asset.processed_audio_sha256!=r.audio_asset.source_audio_sha256:
            raise ValueError('crossed constructed query changed')


class SimpleRunner:
    def __init__(self,directory,*,sleep=time.sleep,request_type=SimpleRequest):
        self.directory=Path(directory);self.sleep=sleep;self.request_type=request_type

    def run(self,request,config,runtime):
        request=self.request_type.model_validate_json(request.model_dump_json());self.directory.mkdir(parents=True,exist_ok=True)
        key=request_key(request,config);path=self.directory/(key+'.json')
        with (self.directory/'.writer.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if path.exists():
                record=json.loads(path.read_text());verify_seal(record)
                if record['config_sha256']!=digest(config.model_dump(mode='json')) or request_key(restore_request(record['request'],self.request_type),config)!=key:raise ValueError('cached identity changed')
                if record['state']=='complete' and verify_assets(SimpleNamespace(audio_assets=[request.audio_asset])):
                    raise ValueError('cached input bytes changed')
                if record['state'] in ('complete','failed'):return record
                value={k:v for k,v in record.items() if k!='sha256'}
            else:value=dict(cache_key=key,config_sha256=digest(config.model_dump(mode='json')),request=request.model_dump(mode='json'),state='running',attempts=[])
            while len(value['attempts'])<config.max_attempts:
                if value['attempts']:self.sleep(config.retry_backoff[min(len(value['attempts'])-1,len(config.retry_backoff)-1)])
                attempt=dict(started_unix_seconds=time.time(),raw_response=None,response=None,error=dict(code='interrupted',retryable=True),usage={'provider_attempted':None},latency_seconds=0.)
                value['attempts'].append(attempt);atomic_json(path,sealed(value));start=time.monotonic()
                try:
                    error=verify_assets(SimpleNamespace(audio_assets=[request.audio_asset]))
                    if error:
                        attempt.update(error=dict(code='input_error',retryable=False),usage={'provider_attempted':False})
                    else:
                        raw,usage=runtime.generate_audio(model_prompt(request,config),[request.audio_asset.path],config,response_regex=response_pattern())
                        attempt.update(raw_response=raw,usage=dict(usage,provider_attempted=True))
                        if usage.get('timeout_exceeded'):attempt['error']=dict(code='timeout',retryable=True)
                        else:
                            try:response=parse_response(raw)
                            except (ValueError,TypeError):attempt['error']=dict(code='malformed_output',retryable=False)
                            else:attempt.update(response=response.model_dump(mode='json'),error=None)
                except (ImportError,OSError):attempt.update(error=dict(code='resource_unavailable',retryable=False),usage={'provider_attempted':False})
                except Exception as exc:
                    unavailable=type(exc).__name__=='OutOfMemoryError' or (isinstance(exc,RuntimeError) and 'out of memory' in str(exc).lower())
                    attempt.update(error=dict(code='resource_unavailable' if unavailable else 'runtime_error',retryable=False),usage={'provider_attempted':None if unavailable else True})
                attempt['latency_seconds']=time.monotonic()-start
                if attempt['error'] is None:value['state']='complete'
                elif not attempt['error']['retryable'] or len(value['attempts'])>=config.max_attempts:value['state']='failed'
                atomic_json(path,sealed(value))
                if value['state']!='running':return sealed(value)
            value['state']='failed';atomic_json(path,sealed(value));return sealed(value)


def summarize_simple(plan,config,directory):
    validate_simple_plan(plan,config);groups=defaultdict(list);records={};missing=[];unavailable=[];evidence={}
    for item in plan['items']:
        groups[item['control']].append(item)
        if not item['execution']:continue
        req=restore_request(item['execution']);key=request_key(req,config);path=Path(directory)/(key+'.json')
        if not path.exists():missing.append(key);continue
        r=json.loads(path.read_text());verify_seal(r)
        if r['config_sha256']!=plan['config_sha256'] or request_key(restore_request(r['request']),config)!=key:raise ValueError('manifest identity mismatch')
        if r['state'] not in ('complete','failed'):missing.append(key);continue
        records[key]=r;evidence[key]=sha256_file(path)
        if r['attempts'][-1]['error'] and r['attempts'][-1]['error']['code'] in ('resource_unavailable','interrupted','timeout'):unavailable.append(key)
        for a in r['attempts']:
            if a['response'] is not None and parse_response(a['raw_response']).model_dump(mode='json')!=a['response']:raise ValueError('raw response differs from saved label')
    def record(item):return records.get(request_key(restore_request(item['execution']),config))
    def label(item):
        r=record(item);return r['attempts'][-1]['response']['label'] if r and r['state']=='complete' else None
    ordinary={i['unit_id']:i for i in groups['ordinary']};checks=[]
    for i in groups['corrupt_input']:
        passed=prepare_audio('corrupt',Path(i['fixture_path']),None,Path(directory)/'fixture-checks').status in ('missing','error')
        checks.append(dict(unit_id=i['unit_id'],control='corrupt_input',passed=passed,provider_attempts=0))
    for i in groups['leakage']:
        req=restore_request(ordinary[i['reference']]['execution']);passed=False
        if i['kind']=='reject':
            value=req.model_dump(mode='json');value[i['forbidden_key']]='private'
            try:SimpleRequest.model_validate(value)
            except ValueError:passed=True
        else:
            a=dict(request=req,system='A',rank=1);b=dict(request=req,system='D',rank=5)
            passed=model_prompt(a['request'],config)==model_prompt(b['request'],config) and request_key(a['request'],config)==request_key(b['request'],config)
        checks.append(dict(unit_id=i['unit_id'],control='leakage',passed=passed,provider_attempts=0))
    counts={'coverage':(sum(label(i) in LABELS[:3] for i in groups['ordinary']),12),
            'errors':(sum(bool(record(i) and record(i)['state']=='failed') for i in groups['ordinary']),12)}
    for kind in ('repeat','identity'):
        counts[kind]=(sum(label(i) in LABELS[:3] and label(i)==label(ordinary[i['reference']]) for i in groups[kind]),10)
    counts.update(silence=(sum(label(i) in ('no_match','insufficient_evidence') for i in groups['silence']),10),synthetic_positive=(sum(label(i)=='strong_match' for i in groups['synthetic_positive']),10),synthetic_negative=(sum(label(i)=='no_match' for i in groups['synthetic_negative']),10))
    for kind in ('corrupt_input','leakage'):counts[kind]=(sum(c['passed'] for c in checks if c['control']==kind),KINDS[kind])
    metrics={name:metric(n,d,*plan['protocol']['thresholds'][name]) for name,(n,d) in counts.items()}
    decision='pending' if missing or unavailable else 'diagnostic-pass' if all(m['passed'] for m in metrics.values()) else 'diagnostic-fail'
    attempts=[a for r in records.values() for a in r['attempts']];usage=Counter()
    for a in attempts:
        for k,v in a['usage'].items():
            if k.endswith('_tokens') and type(v) is int:usage[k]+=v
    return sealed(dict(task=plan['task'],diagnostic_decision=decision,final_authorized=False,semantic_validity='unvalidated',human_observations=0,human_agreement=None,metrics=metrics,config_sha256=plan['config_sha256'],plan_sha256=plan['sha256'],protocol_sha256=plan['protocol_sha256'],pool_sha256=plan['pool_sha256'],missing=missing,unavailable=unavailable,evidence=evidence,checks=checks,scheduled_generations=62,terminal_manifests=len(records),label_distribution=dict(Counter(label(i) or 'missing_or_error' for i in groups['ordinary'])),insufficient_evidence=sum(label(i)=='insufficient_evidence' for i in groups['ordinary']),errors=sum(r['state']=='failed' for r in records.values()),provider_attempts=sum(a['usage'].get('provider_attempted') is True for a in attempts),unknown_attempts=sum(a['usage'].get('provider_attempted') is None for a in attempts),token_usage=dict(usage),model_load_seconds=sum(a['usage'].get('load_seconds',0) for a in attempts),generation_seconds=sum(a['usage'].get('generation_seconds',0) for a in attempts),format_setup_seconds=sum(a['usage'].get('format_setup_seconds',0) for a in attempts),adapter_seconds_excluding_load=sum(a['latency_seconds']-a['usage'].get('load_seconds',0) for a in attempts),api_charge=0,total_monetary_cost=None,unmeasured_costs=['hardware','electricity']))
