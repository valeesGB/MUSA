#!/usr/bin/env python3
"""Bounded native open-model development checks on fixed development inputs."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.configuration import build_config,validate_runtime_config
from musa.judging.contracts import ExecutionInput,JudgeRequest,RunConfig,cache_key
from musa.judging.omni import OmniAdapter
from musa.judging.protocol import load_protocol,sha256_file
from musa.judging.runner import Runner,atomic_json,prepare_audio


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pool',type=Path,default=Path('output/judges/v1/pools/pool.json'))
    p.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/v1.3'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--device',default='cuda:0,1')
    a=p.parse_args()
    protocol=load_protocol(a.protocol)
    config=build_config('local_audio',a.protocol,device=a.device)
    config_path=a.output/'config.json'
    if config_path.exists() and RunConfig.model_validate_json(config_path.read_text())!=config:
        raise ValueError('refusing to overwrite a stale development configuration; use a new output directory')
    atomic_json(config_path,config.model_dump(mode='json'))
    validate_runtime_config(config,a.protocol,device=a.device)
    pool=json.loads(a.pool.read_text());query_id=protocol['splits']['development'][0]
    entries=sorted((e for e in pool['candidates'] if e['split']=='development' and e['query_id']==query_id),key=lambda e:e['candidate_id'])
    if len(entries)<2:raise ValueError('need two eligible development candidates')
    runner=Runner(a.output/'runs')
    if config.environment.get('candidate_runtime') == 'moss_music':
        from musa.judging.moss import MossAdapter
        adapter=MossAdapter(device=a.device)
    elif config.environment.get('candidate_runtime') == 'qwen3_omni_instruct':
        from musa.judging.omni import InstructOmniAdapter
        adapter=InstructOmniAdapter(device=a.device)
    else:
        adapter=OmniAdapter(device=a.device)
    results=[]
    for mode,count in [('pointwise',1),('pairwise',2)]:
        chosen=entries[:count]
        if any(e['query']!=chosen[0]['query'] for e in chosen):raise ValueError('query mismatch')
        request=JudgeRequest(request_id='dev-'+mode,presentation_id='0',family='local_audio',mode=mode,query=chosen[0]['query'],candidates=[{'candidate_id':e['candidate_id']} for e in chosen])
        assets=[prepare_audio(e['candidate_id'],a.pool.parent/e['audio_ref'],e['audio_sha256'],a.output/'processed') for e in chosen]
        ex=ExecutionInput(request=request,audio_assets=assets)
        m=runner.run(ex,config,adapter)
        assert runner.run(ex,config,adapter)==m
        last=m.attempts[-1]
        results.append(dict(mode=mode,state=m.state,attempts=len(m.attempts),error=last.error.code if last.error else None,usage=last.usage,latency_seconds=last.latency_seconds,manifest_sha256=sha256_file(a.output/'runs'/f'{cache_key(ex,config)}.json'),resume_unchanged=True))
        atomic_json(a.output/'receipt.json',dict(split='development',config=config.model_dump(mode='json'),pool_sha256=sha256_file(a.pool),results=results))
        print(json.dumps(results[-1]),flush=True)
        if m.state=='failed' and last.error.code=='resource_unavailable':break
    return 0 if len(results)==2 and all(r['state']=='complete' for r in results) else 1


if __name__=='__main__':raise SystemExit(main())
