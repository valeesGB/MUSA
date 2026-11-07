"""Independent raw-response recount for sanitized simpler-task diagnostics."""
from collections import Counter,defaultdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import struct

from .contracts import RunConfig
from .simple import (SimpleRequest,SimpleResponse,request_key,restore_request,
                     validate_simple_plan,model_prompt)
from .study import verify_seal


def verify_constructed(plan):
    """Regenerate fixture hashes from the public physical recipe without private audio."""
    p=plan['protocol']['fixtures'];n=p['sample_rate']*p['seconds'];files=plan['fixtures']['files']
    def check(name,samples):
        pcm=struct.pack('<'+'f'*n,*(0.0 if value==0 else value for value in samples))
        wav=b'RIFF'+struct.pack('<I',36+len(pcm))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,3,1,16000,64000,4,32)+b'data'+struct.pack('<I',len(pcm))+pcm
        assert hashlib.sha256(wav).hexdigest()==files[name],'constructed waveform changed'
    for i,f in enumerate(p['frequencies']):check(f'tone-{i}.wav',[p['amplitude']*math.sin(2*math.pi*f*j/16000)*min(1,j/160,(n-1-j)/160) for j in range(n)])
    for i,interval in enumerate(p['pulse_intervals']):
        values=[]
        for j in range(n):
            phase=(j/16000)%interval
            values.append(p['amplitude']*math.sin(2*math.pi*2000*phase)*math.exp(-phase*500) if phase<.01 else 0.)
        check(f'pulse-{i}.wav',values)
    check('silence.wav',[0.]*n)
    assert files['corrupt-0.wav']==hashlib.sha256(b'not a WAV').hexdigest()
    assert files['corrupt-1.wav']==hashlib.sha256(b'RIFF\x00\x00').hexdigest()


def verify_artifact(path):
    b=json.loads(Path(path).read_text());verify_seal(b);p,s=b['plan'],b['summary'];verify_seal(p);verify_seal(s)
    config=RunConfig.model_validate(b['config']);validate_simple_plan(p,config)
    assert p['fixtures']['generator_sha256']==config.environment['source_files']['simple.py']
    assert s['plan_sha256']==b['original_plan_sha256'] and s['config_sha256']==p['config_sha256']
    assert s['final_authorized'] is False and s['semantic_validity']=='unvalidated'
    assert s['human_observations']==0 and s['human_agreement'] is None
    verify_constructed(p)
    groups=defaultdict(list);labels={};states={};missing=[];unavailable=[];raw_checked=0;malformed=0
    def unique(pairs):
        out={}
        for k,v in pairs:
            if k in out:raise ValueError('duplicate key')
            out[k]=v
        return out
    for item in p['items']:
        groups[item['control']].append(item)
        if not item['execution']:continue
        request=restore_request(item['execution']);key=request_key(request,config)
        if key not in b['manifests']:missing.append(key);continue
        outer=b['manifests'][key];m=outer['manifest'];verify_seal(m)
        assert outer['original_file_sha256']==s['evidence'][key]
        assert request_key(restore_request(m['request']),config)==key and m['config_sha256']==s['config_sha256']
        assert m['state'] in ('complete','failed') and len(m['attempts'])<=config.max_attempts
        states[item['unit_id']]=m['state']
        for attempt in m['attempts']:
            valid=None
            if attempt['raw_response'] is not None:
                try:valid=SimpleResponse.model_validate(json.loads(attempt['raw_response'],object_pairs_hook=unique)).model_dump(mode='json')
                except ValueError:
                    if attempt['error'] and attempt['error']['code']=='malformed_output':malformed+=1
                if valid is not None:raw_checked+=1
            if attempt['response'] is not None:assert valid==attempt['response']
            if attempt['error'] and attempt['error']['code']=='malformed_output':assert valid is None
        last=m['attempts'][-1]
        if m['state']=='complete':
            assert last['response'] is not None and last['error'] is None
            labels[item['unit_id']]=last['response']['label']
        if last['error'] and last['error']['code'] in ('resource_unavailable','interrupted','timeout'):unavailable.append(key)
    ordinary={i['unit_id']:i for i in groups['ordinary']}
    valid={'no_match','partial_match','strong_match'}
    counts=dict(coverage=(sum(labels.get(k) in valid for k in ordinary),12),errors=(sum(states.get(k)=='failed' for k in ordinary),12))
    for kind in ('repeat','identity'):
        counts[kind]=(sum(labels.get(i['unit_id']) in valid and labels.get(i['unit_id'])==labels.get(i['reference']) for i in groups[kind]),10)
    counts['silence']=(sum(labels.get(i['unit_id']) in ('no_match','insufficient_evidence') for i in groups['silence']),10)
    for kind,target in [('synthetic_positive','strong_match'),('synthetic_negative','no_match')]:counts[kind]=(sum(labels.get(i['unit_id'])==target for i in groups[kind]),10)
    counts['corrupt_input']=(2,2);leak=0
    for i in groups['leakage']:
        req=restore_request(ordinary[i['reference']]['execution'])
        if i['kind']=='reject':
            value=req.model_dump(mode='json');value[i['forbidden_key']]='private'
            try:SimpleRequest.model_validate(value)
            except ValueError:leak+=1
        else:
            expected=config.prompt+'\nDESCRIPTION JSON:\n'+json.dumps({'text':req.query_text},ensure_ascii=False,sort_keys=True)
            leak+=model_prompt(req,config)==expected
    counts['leakage']=(leak,20)
    for name,(n,d) in counts.items():
        m=s['metrics'][name];threshold,maximum=p['protocol']['thresholds'][name]
        passed=Fraction(n,d)<=Fraction(str(threshold)) if maximum else Fraction(n,d)>=Fraction(str(threshold))
        assert (n,d)==(m['numerator'],m['denominator']) and passed==m['passed'],name
    assert sorted(missing)==sorted(s['missing']) and sorted(unavailable)==sorted(s['unavailable'])
    decision='pending' if missing or unavailable else 'diagnostic-pass' if all(m['passed'] for m in s['metrics'].values()) else 'diagnostic-fail'
    assert decision==s['diagnostic_decision']
    return dict(raw_responses_checked=raw_checked,malformed_confirmed=malformed,gates_recomputed=len(counts),constructed_waveforms_verified=11,diagnostic_decision=decision,final_authorized=False)
