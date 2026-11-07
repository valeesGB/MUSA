#!/usr/bin/env python3
"""Fresh blinded non-final MOSS comparison of FIGMA versus frozen A/B/D ranks."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.figma_comparison import prepare,validate,config,summarize
from musa.judging.benchmark import BenchmarkRequest
from musa.judging.contracts import RunConfig
from musa.judging.runner import atomic_json
from musa.judging.simple import SimpleRunner,restore_request,request_key,public_seal
from musa.judging.study import sealed,verify_seal


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['prepare','run','worker','summarize','verify'])
    p.add_argument('--base',type=Path,default=Path('output/judges/figma-v1/moss'))
    p.add_argument('--device',choices=['cuda:0','cuda:1'])
    p.add_argument('--max-new',type=int)
    p.add_argument('--artifact',type=Path,default=Path('docs/experiments/artifacts/figma-retrieval-v1/comparison.json'))
    a=p.parse_args();base=a.base
    if a.command=='verify':
        b=json.loads(a.artifact.read_text());verify_seal(b)
        configs={d:RunConfig.model_validate(c) for d,c in b['configs'].items()}
        actual=summarize(b['plan'],configs,b['manifests'])
        if actual!=b['summary']:raise ValueError('summary mismatch')
        print(json.dumps(dict(status=actual['status'],slots=len(b['plan']['slots']),fresh_labels=actual['fresh_labels'],preference=actual['preference'])));return
    if a.command=='prepare':
        plan,configs=prepare(base,'output/figma-v1/retrieval.json','output/judges/v1/pools/private-map.json','output/judges/default-v2.1/moss/plan.json')
        values={base/'plan.json':plan}|{base/'workers'/d.replace(':','-')/'config.json':c.model_dump(mode='json') for d,c in configs.items()}
        for path,value in values.items():
            if path.exists() and json.loads(path.read_text())!=value:raise ValueError('different frozen comparison')
            atomic_json(path,value)
        print(json.dumps(dict(slots=len(plan['slots']),requests=len(plan['items']))));return
    plan=json.loads((base/'plan.json').read_text());configs={d:RunConfig.model_validate_json((base/'workers'/d.replace(':','-')/'config.json').read_text()) for d in ('cuda:0','cuda:1')}
    validate(plan,configs)
    from musa.judging.protocol import sha256_file
    if sha256_file(Path('output/figma-v1/retrieval.json'))!=plan['retrieval_sha256'] or sha256_file(Path('output/judges/v1/pools/private-map.json'))!=plan['old_private_sha256']:raise ValueError('source evidence changed')
    if any(c!=config(d) for d,c in configs.items()):raise ValueError('stale runtime')
    if a.command=='worker':
        from musa.judging.moss import MossRuntime
        if a.device is None:raise ValueError('device required')
        runtime=MossRuntime(a.device);runner=SimpleRunner(base/'workers'/a.device.replace(':','-')/'runs',request_type=BenchmarkRequest);new=0
        for item in plan['items']:
            if item['device']!=a.device:continue
            req=restore_request(item['execution'],BenchmarkRequest)
            cached=(runner.directory/(request_key(req,configs[a.device])+'.json')).exists()
            if not cached and a.max_new is not None and new>=a.max_new:break
            result=runner.run(req,configs[a.device],runtime)
            if not cached:new+=1
            print(json.dumps(dict(unit=item['unit_id'],state=result['state'])),flush=True)
        return
    if a.command=='run':
        processes=[];logs=[];start=time.monotonic()
        try:
            for d in configs:
                log=(base/'workers'/d.replace(':','-')/'execution.log').open('a');logs.append(log)
                args=[sys.executable,__file__,'worker','--base',str(base),'--device',d]
                if a.max_new is not None:args+=['--max-new',str(a.max_new)]
                processes.append(subprocess.Popen(args,stdout=log,stderr=subprocess.STDOUT))
            exits=[proc.wait() for proc in processes]
        except BaseException:
            for proc in processes:
                if proc.poll() is None:proc.terminate()
            for proc in processes:
                try:proc.wait(timeout=15)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
            raise
        finally:
            for log in logs:log.close()
        phases=base/'deployments.json'
        history=json.loads(phases.read_text()) if phases.exists() else []
        history.append(dict(exit_codes=exits,wall_seconds=time.monotonic()-start,max_new=a.max_new))
        atomic_json(phases,history)
        if any(exits):raise RuntimeError('worker failed; inspect preserved journals')
        return
    manifests={}
    for i in plan['items']:
        req=restore_request(i['execution'],BenchmarkRequest);c=configs[i['device']]
        path=base/'workers'/i['device'].replace(':','-')/'runs'/(request_key(req,c)+'.json')
        if path.exists():manifests[i['unit_id']]=json.loads(path.read_text())
    summary=summarize(plan,configs,manifests)
    public=sealed(dict(kind='figma-comparison-v1',plan=public_seal(plan),configs={d:c.model_dump(mode='json') for d,c in configs.items()},manifests={u:public_seal(m) for u,m in manifests.items()},summary=summary))
    atomic_json(a.artifact,public);print(json.dumps(summary))


if __name__=='__main__':main()
