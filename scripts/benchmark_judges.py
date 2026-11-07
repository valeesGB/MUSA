#!/usr/bin/env python3
"""Default simple MOSS A/B/D benchmark; two replicas, non-final queries only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.benchmark import (BenchmarkRequest,worker_config,prepare_benchmark,
    validate_benchmark,summarize_benchmark)
from musa.judging.contracts import RunConfig
from musa.judging.runner import atomic_json
from musa.judging.simple import SimpleRunner,restore_request,request_key,public_seal
from musa.judging.study import verify_seal,sealed


def load(base,protocol):
    from musa.judging.study import audit_pool
    from musa.judging.contracts import digest
    from musa.judging.protocol import sha256_file
    plan=json.loads((base/'plan.json').read_text());configs={d:RunConfig.model_validate_json((base/'workers'/d.replace(':','-')/'config.json').read_text()) for d in plan['devices']}
    source=Path(json.loads((base/'source.json').read_text())['pool_dir'])
    if digest(audit_pool(source))!=plan['pool_sha256'] or sha256_file(source/'private-map.json')!=plan['private_map_sha256']:
        raise ValueError('frozen source pool changed')
    for d,c in configs.items():
        if c!=worker_config(protocol,d):raise ValueError('stale benchmark deployment')
    validate_benchmark(plan,configs);return plan,configs


def export(base,plan,configs,summary,output):
    from musa.judging.protocol import sha256_file
    records={}
    for unit,e in summary['evidence'].items():
        path=base/'workers'/e['device'].replace(':','-')/'runs'/(e['cache_key']+'.json');m=json.loads(path.read_text());verify_seal(m)
        if sha256_file(path)!=e['file_sha256']:raise ValueError('evidence changed')
        records[unit]=dict(original_file_sha256=e['file_sha256'],manifest=public_seal(m))
    atomic_json(output,sealed(dict(kind='exploratory-moss-configuration-benchmark',original_plan_sha256=plan['sha256'],plan=public_seal(plan),configs={d:c.model_dump(mode='json') for d,c in configs.items()},summary=summary,manifests=records)))


def report(bundle):
    b=json.loads(bundle.read_text());verify_seal(b);s=b['summary'];lines=['# MOSS preference benchmark','',
        'Exploratory model-derived assessment, not human relevance accuracy. Default task: one clip, categorical semantic relevance. Two MOSS replicas, one per GPU. Final split quarantined.','',
        f"Status: **{s['status']}**. MOSS preference under the frozen rule: **{', '.join(s['model_preference']) or 'inconclusive'}**.",'',
        '| Configuration | Strong / fixed slots | Partial | No match | Insufficient | Unassessed | Unique query wins | Shared query wins |',
        '| --- | --- | --- | --- | --- | --- | --- | --- |']
    for system,c in s['aggregate']['totals'].items():lines.append(f"| {system} | {c.get('strong_match',0)}/{c['ranked_slots']} | {c.get('partial_match',0)} | {c.get('no_match',0)} | {c.get('insufficient_evidence',0)} | {c.get('unassessed',0)} | {s['aggregate']['unique_query_wins'][system]} | {s['aggregate']['tied_query_wins'][system]} |")
    lines+=['',s['aggregate']['preference_rule']+'. Unassessed/excluded slots remain in fixed denominators; they are not labeled no-match. Unequal input availability can affect strong-match yield.','',
        '| Query | A strong/partial | B strong/partial | D strong/partial | Preferred |','| --- | --- | --- | --- | --- |']
    for q,v in s['aggregate']['per_query'].items():
        cells=[f"{v['counts'][x].get('strong_match',0)}/{v['counts'][x].get('partial_match',0)}" for x in ['A','B','D']]
        lines.append('| '+q+' | '+' | '.join(cells)+' | '+', '.join(v['winners'])+' |')
    lines+=['','| Device | Terminal | Generations | Input / output tokens | Generation seconds | Format seconds | Load seconds | Peak VRAM bytes |','| --- | --- | --- | --- | --- | --- | --- | --- |']
    for d,v in s['per_device'].items():lines.append(f"| {d} | {v['terminal']} | {v['provider_attempts']} | {v['input_tokens']} / {v['output_tokens']} | {v['generation_seconds']:.3f} | {v['format_setup_seconds']:.3f} | {v['model_load_seconds']:.3f} | {v['peak_vram_bytes']} |")
    m=s['cross_device_consistency'];lines+=['',f"Cross-device label consistency: {m['numerator']}/{m['denominator']}, required >= {m['threshold']}.",
        f"Ranked slots: {s['ranked_slots']}; unique ordinary units: {s['ordinary_units']}; planned generations including device controls: {s['scheduled_generations']}; missing {len(s['missing'])}, failed {len(s['failed'])}.",'',
        'Preference concerns descriptive audible relevance only; exact BPM/key compliance remains a separate automatic evaluation. Per-device generation/load times are aggregate work, not parallel wall-clock duration. API charge zero; total monetary cost null (hardware/electricity unmeasured). Zero human observations, agreement null. Prior diagnostic failures are preserved. This is a user-selected operational default, not a validated judge go.','']
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    for name in ('prepare','run','worker','summarize'):
        q=sub.add_parser(name);q.add_argument('--base',type=Path,default=Path('output/judges/default-v2.1/moss'));q.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/simple-v2.1'))
        if name in ('prepare','run'):q.add_argument('--pool-dir',type=Path,default=Path('output/judges/v1/pools'))
        if name=='run':q.add_argument('--max-new-per-worker',type=int)
        if name=='worker':q.add_argument('--device',choices=['cuda:0','cuda:1'],required=True);q.add_argument('--max-new',type=int)
        if name=='summarize':q.add_argument('--artifact',type=Path,required=True);q.add_argument('--report',type=Path,required=True)
    v=sub.add_parser('verify');v.add_argument('artifact',type=Path)
    a=p.parse_args()
    if a.command=='verify':
        from musa.judging.benchmark_verify import verify_artifact
        print(json.dumps(verify_artifact(a.artifact)));return
    if a.command=='prepare' or (a.command=='run' and not (a.base/'plan.json').exists()):
        plan,configs=prepare_benchmark(a.pool_dir,a.protocol,a.base)
        values={a.base/'plan.json':plan,a.base/'source.json':{'pool_dir':str(a.pool_dir.resolve())}}|{a.base/'workers'/d.replace(':','-')/'config.json':c.model_dump(mode='json') for d,c in configs.items()}
        for path,value in values.items():
            if path.exists() and json.loads(path.read_text())!=value:raise ValueError('refusing different frozen benchmark')
            atomic_json(path,value)
        print(json.dumps(dict(plan_sha256=plan['sha256'],slots=len(plan['slots']),requests=len(plan['items']))),flush=True)
        if a.command=='prepare':return
    plan,configs=load(a.base,a.protocol)
    if a.command=='worker':
        from musa.judging.moss import MossRuntime
        runtime=MossRuntime(a.device);runner=SimpleRunner(a.base/'workers'/a.device.replace(':','-')/'runs',request_type=BenchmarkRequest);new=0
        for item in plan['items']:
            if item['device']!=a.device:continue
            req=restore_request(item['execution'],BenchmarkRequest);path=runner.directory/(request_key(req,configs[a.device])+'.json');cached=path.exists()
            if a.max_new is not None and not cached and new>=a.max_new:break
            r=runner.run(req,configs[a.device],runtime)
            if not cached:new+=1
            print(json.dumps(dict(device=a.device,unit_id=item['unit_id'],state=r['state'],attempts=len(r['attempts']))),flush=True)
        return
    if a.command=='summarize':
        s=summarize_benchmark(plan,configs,a.base);atomic_json(a.base/'summary.json',s);export(a.base,plan,configs,s,a.artifact);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(report(a.artifact));print(json.dumps(dict(status=s['status'],preference=s['model_preference'],cross_device=s['cross_device_consistency'])));return
    processes=[];logs=[];start=time.monotonic()
    try:
        for d in plan['devices']:
            log=(a.base/'workers'/d.replace(':','-')/'execution.log').open('a');logs.append(log)
            args=[sys.executable,str(Path(__file__).resolve()),'worker','--base',str(a.base),'--protocol',str(a.protocol),'--device',d]
            if a.max_new_per_worker is not None:args+=['--max-new',str(a.max_new_per_worker)]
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
    atomic_json(a.base/'last-deployment.json',dict(devices=plan['devices'],exit_codes=exits,wall_seconds=time.monotonic()-start,placement='two independent replicas'))
    if any(exits):raise RuntimeError('worker failed; preserved journals may be resumed')


if __name__=='__main__':main()
