#!/usr/bin/env python3
"""Prepare/run/recount/export the separate development-only relevance diagnostic."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.contracts import RunConfig
from musa.judging.runner import atomic_json
from musa.judging.simple import (SimpleRunner,build_simple_config,validate_simple_config,
    prepare_simple_plan,validate_simple_plan,restore_request,request_key,summarize_simple)
from musa.judging.study import sealed,verify_seal


def sanitize(value):
    if isinstance(value,list):return [sanitize(v) for v in value]
    if isinstance(value,dict):return {k:sanitize(v) for k,v in value.items() if k not in ('path','fixture_path','protocol_dir')}
    return value


def public_seal(value):return sealed(sanitize({k:v for k,v in value.items() if k!='sha256'}))


def export(base,output):
    from musa.judging.protocol import sha256_file
    plan=json.loads((base/'plan.json').read_text());summary=json.loads((base/'summary.json').read_text());config=json.loads((base/'config.json').read_text())
    verify_seal(plan);verify_seal(summary);manifests={}
    for key,h in summary['evidence'].items():
        path=base/'runs'/(key+'.json');m=json.loads(path.read_text());verify_seal(m)
        if sha256_file(path)!=h:raise ValueError('manifest changed')
        manifests[key]=dict(original_file_sha256=h,manifest=public_seal(m))
    value=sealed(dict(kind='simple-relevance-development',original_plan_sha256=plan['sha256'],config=config,plan=public_seal(plan),summary=summary,manifests=manifests))
    atomic_json(output,value);return value


def report(paths):
    bundles=[json.loads(p.read_text()) for p in paths]
    for b in bundles:verify_seal(b)
    names=[b['config']['environment']['candidate_runtime'] for b in bundles]
    lines=['# Simpler relevance development diagnostics','',
        'Recorded development evidence. Diagnostic gates do not establish natural-loop semantic validity or authorize final inference. Constructed controls have mechanistic labels; real loops have no human reference labels.','',
        '| Check | Threshold | '+' | '.join(names)+' |','| --- | --- | '+' | '.join('---' for _ in names)+' |']
    for name in bundles[0]['summary']['metrics']:
        ms=[b['summary']['metrics'][name] for b in bundles]
        lines.append('| '+name+' | '+ms[0]['comparison']+' '+str(ms[0]['threshold'])+' | '+' | '.join(f"{m['numerator']}/{m['denominator']} ({'pass' if m['passed'] else 'fail'})" for m in ms)+' |')
    lines+=['','| Model | Decision | Generations | Errors | Insufficient real labels | Input / output tokens | Generation seconds | Format setup seconds | Model load seconds |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for n,b in zip(names,bundles):
        s=b['summary'];u=s['token_usage'];lines.append(f"| {n} | {s['diagnostic_decision']} | {s['provider_attempts']} | {s['errors']} | {s['insufficient_evidence']} | {u.get('input_tokens',0)} / {u.get('output_tokens',0)} | {s['generation_seconds']:.3f} | {s['format_setup_seconds']:.3f} | {s['model_load_seconds']:.3f} |")
    for n,b in zip(names,bundles):
        s=b['summary']
        lines+=['',f"{n} real-loop label distribution: `{json.dumps(s['label_distribution'],sort_keys=True)}`. Config `{s['config_sha256']}`; original plan `{s['plan_sha256']}`.",'']
    lines+=['Each model has 12 real development units across all five development queries; 10 repeats, 10 ID aliases, 10 silence trials and 20 crossed constructed controls produce 62 generations. Two corrupt-input fixtures and 20 metadata checks make no provider requests. No pairwise preference, production ratings or old-score conversion.','',
        'Local API charge is zero; total monetary cost is null because hardware/electricity are unmeasured. Latencies and token counts are observed values; interrupted unknown attempts are separate in JSON. No final inference, paid calls, excluded-session access or new human collection. Human observations zero, agreement null.','']
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    prep=sub.add_parser('prepare');prep.add_argument('--model',choices=['qwen','moss'],default='moss');prep.add_argument('--device');prep.add_argument('--base',type=Path,required=True);prep.add_argument('--pool-dir',type=Path,default=Path('output/judges/v1/pools'));prep.add_argument('--fixtures',type=Path,default=Path('output/judges/simple-v2.1/fixtures'));prep.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/simple-v2.1'))
    for name in ('run','summarize'):
        q=sub.add_parser(name);q.add_argument('--base',type=Path,required=True);q.add_argument('--protocol',type=Path)
        if name=='run':q.add_argument('--max-new',type=int)
        else:q.add_argument('--artifact',type=Path,required=True)
    v=sub.add_parser('verify');v.add_argument('artifact',type=Path)
    r=sub.add_parser('report');r.add_argument('artifacts',type=Path,nargs='+');r.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.command=='verify':
        from musa.judging.simple_verify import verify_artifact
        print(json.dumps(verify_artifact(a.artifact)));return
    if a.command=='report':
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(report(a.artifacts));return
    if a.command=='prepare':
        config=build_simple_config(a.model,a.protocol,device=a.device);plan=prepare_simple_plan(a.pool_dir,a.protocol,config,a.base,a.fixtures)
        values={'config.json':config.model_dump(mode='json'),'plan.json':plan,'model.json':{'model':a.model}}
        for name,value in values.items():
            dest=a.base/name
            if dest.exists() and json.loads(dest.read_text())!=value:raise ValueError('refusing to overwrite frozen simple bundle')
            atomic_json(dest,value)
        print(json.dumps(dict(model=a.model,items=len(plan['items']),sha256=plan['sha256'])));return
    model=json.loads((a.base/'model.json').read_text())['model'];config=RunConfig.model_validate_json((a.base/'config.json').read_text());plan=json.loads((a.base/'plan.json').read_text());a.protocol=a.protocol or Path('benchmarks/judges')/plan['task'].replace('musa-simple-relevance-','simple-');validate_simple_config(config,model,a.protocol);validate_simple_plan(plan,config)
    if a.command=='summarize':
        summary=summarize_simple(plan,config,a.base/'runs');atomic_json(a.base/'summary.json',summary);export(a.base,a.artifact);print(json.dumps(dict(model=model,decision=summary['diagnostic_decision'],metrics=summary['metrics'])));return
    if model=='qwen':
        from musa.judging.omni import InstructOmniRuntime
        runtime=InstructOmniRuntime()
    else:
        from musa.judging.moss import MossRuntime
        runtime=MossRuntime(config.environment['device'])
    runner=SimpleRunner(a.base/'runs');new=0
    for item in plan['items']:
        if not item['execution']:continue
        req=restore_request(item['execution']);key=request_key(req,config);cached=(a.base/'runs'/(key+'.json')).exists()
        if a.max_new is not None and not cached and new>=a.max_new:break
        result=runner.run(req,config,runtime)
        if not cached:new+=1
        print(json.dumps(dict(unit_id=item['unit_id'],control=item['control'],state=result['state'],attempts=len(result['attempts']))),flush=True)


if __name__=='__main__':main()
