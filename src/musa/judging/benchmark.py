"""Blinded exploratory A/B/D benchmarking with two device-bound MOSS replicas."""
from collections import Counter,defaultdict
import json
from pathlib import Path
from typing import Literal

from .contracts import RunConfig,digest
from .protocol import load_protocol,sha256_file
from .runner import atomic_json,prepare_audio
from .simple import (SimpleRequest,SimpleRunner,build_simple_config,load_simple_protocol,
                     restore_request,request_key,parse_response)
from .study import audit_pool,sealed,verify_seal,metric


class BenchmarkRequest(SimpleRequest):
    schema_version:Literal['simple-benchmark-v2.1']='simple-benchmark-v2.1'
    split:Literal['development','pilot']='development'


def worker_config(protocol,device):
    c=build_simple_config('moss',Path(protocol),device=device)
    env=dict(c.environment,task_mode='exploratory-configuration-benchmark',deployment='one-replica-per-device',
        execution_cli_sha256=sha256_file(Path(__file__).resolve().parents[3]/'scripts/benchmark_judges.py'))
    return c.model_copy(update={'environment':env})


def prepare_benchmark(pool_dir,protocol,base,devices=('cuda:0','cuda:1')):
    base=Path(base);p=load_simple_protocol(protocol);policy=p['benchmark']
    if list(devices)!=['cuda:0','cuda:1']:raise ValueError('benchmark requires one replica on each GPU')
    if policy['splits']!=['development','pilot'] or policy['systems']!=['A','B','D'] or policy['top_k']!=5:
        raise ValueError('unsupported benchmark scope')
    pool=audit_pool(pool_dir);private=json.loads((Path(pool_dir)/'private-map.json').read_text())
    native=load_protocol(Path(p['native_profiles']['moss']));allowed=set(native['splits']['development']+native['splits']['pilot'])
    entries=[e for e in pool['candidates'] if e['split'] in policy['splits']]
    if any(e['query_id'] not in allowed for e in entries):raise ValueError('final split leakage')
    configs={d:worker_config(protocol,d) for d in devices};lookup={};items=[]
    for e in sorted(entries,key=lambda e:digest([p['seed'],'benchmark',e['query_id'],e['audio_sha256']])):
        identity=(e['query_id'],e['audio_sha256'])
        if identity in lookup:raise ValueError('duplicate query/audio unit')
        unit='bm-'+digest(identity)[:24];device=devices[len(items)%2]
        asset=prepare_audio(e['candidate_id'],Path(pool_dir)/e['audio_ref'],e['audio_sha256'],base/'processed')
        if asset.status!='ready':raise ValueError('benchmark source unavailable')
        req=BenchmarkRequest(request_id=unit,query_id=e['query_id'],split=e['split'],candidate_id=e['candidate_id'],query_text=e['query']['text'],audio_asset=asset)
        item=dict(unit_id=unit,control='ordinary',device=device,reference=None,execution=req.model_dump(mode='json'))
        items.append(item);lookup[identity]=item
    slots=[]
    for s in private['slots']:
        if s['split'] not in policy['splits']:continue
        if s['query_id'] not in allowed or s['system'] not in policy['systems']:raise ValueError('slot scope changed')
        unit=lookup.get((s['query_id'],s.get('audio_sha256')))
        if s['status']=='ready' and (unit is None or unit['execution']['candidate_id']!=s['candidate_id']):raise ValueError('ranked slot has no blinded input')
        slots.append({k:s.get(k) for k in ('query_id','split','system','rank','status','candidate_id')}|{'unit_id':unit['unit_id'] if s['status']=='ready' else None})
    byquery=defaultdict(list)
    for item in items:byquery[item['execution']['query_id']].append(item)
    if set(byquery)!=allowed:raise ValueError('incomplete benchmark query coverage')
    for q in sorted(byquery):
        original=min(byquery[q],key=lambda i:digest([p['seed'],'cross-device',i['unit_id']]))
        req=restore_request(original['execution'],BenchmarkRequest).model_copy(update={'request_id':original['unit_id']+'-cross','presentation_id':'cross-device'})
        device=devices[1-devices.index(original['device'])]
        items.append(dict(unit_id=original['unit_id']+'-cross',control='cross_device',device=device,reference=original['unit_id'],execution=req.model_dump(mode='json')))
    plan=sealed(dict(kind='exploratory-configuration-benchmark',final_authorized=False,human_ground_truth=False,
        protocol=p,protocol_text=(Path(protocol)/'protocol.json').read_text(),protocol_sha256=sha256_file(Path(protocol)/'protocol.json'),
        pool_sha256=digest(pool),private_map_sha256=sha256_file(Path(pool_dir)/'private-map.json'),
        allowed_queries=sorted(allowed),systems=policy['systems'],devices=list(devices),
        inventory=[dict(query_id=e['query_id'],split=e['split'],candidate_id=e['candidate_id'],query_text=e['query']['text'],audio_sha256=e['audio_sha256']) for e in entries],
        config_sha256={d:digest(c.model_dump(mode='json')) for d,c in configs.items()},slots=slots,items=items))
    validate_benchmark(plan,configs);return plan,configs


def validate_benchmark(plan,configs):
    verify_seal(plan)
    if plan['final_authorized'] is not False or plan['human_ground_truth'] is not False:raise ValueError('validated/final claims forbidden')
    if json.loads(plan['protocol_text'])!=plan['protocol']:raise ValueError('protocol changed')
    if plan['allowed_queries']!=sorted(plan['protocol']['benchmark']['query_splits']) or plan['systems']!=['A','B','D']:
        raise ValueError('benchmark/final scope changed')
    if plan['devices']!=['cuda:0','cuda:1'] or set(configs)!=set(plan['devices']):raise ValueError('two distinct devices required')
    for d,c in configs.items():
        if c.environment['device']!=d or c.environment['gpu_devices']!=[int(d[-1])]:raise ValueError('worker placement changed')
        if digest(c.model_dump(mode='json'))!=plan['config_sha256'][d] or c.protocol_sha256!=plan['protocol_sha256']:raise ValueError('worker/config changed')
        from .contracts import text_sha256
        if text_sha256(plan['protocol_text'])!=c.protocol_sha256:raise ValueError('protocol identity changed')
    scope=Counter((s['query_id'],s['system']) for s in plan['slots'])
    if set(scope)!={(q,s) for q in plan['allowed_queries'] for s in plan['systems']} or any(n!=5 for n in scope.values()):raise ValueError('ranked-slot denominator changed')
    for q,s in scope:
        if sorted(i['rank'] for i in plan['slots'] if (i['query_id'],i['system'])==(q,s))!=[1,2,3,4,5]:raise ValueError('rank order changed')
    items={i['unit_id']:i for i in plan['items']}
    if len(items)!=len(plan['items']):raise ValueError('duplicate benchmark unit')
    keys=set();ordinary=[]
    for item in plan['items']:
        r=restore_request(item['execution'],BenchmarkRequest)
        if r.query_id not in plan['allowed_queries'] or r.split!=plan['protocol']['benchmark']['query_splits'].get(r.query_id):raise ValueError('final query forbidden')
        k=(item['device'],request_key(r,configs[item['device']]))
        if k in keys:raise ValueError('presentation collision')
        keys.add(k)
        if item['control']=='ordinary':ordinary.append(item)
        elif item['control']=='cross_device':
            original=items[item['reference']];a=restore_request(original['execution'],BenchmarkRequest)
            if original['control']!='ordinary' or item['device']==original['device'] or r.query_text!=a.query_text or r.query_id!=a.query_id or r.audio_asset.processed_audio_sha256!=a.audio_asset.processed_audio_sha256:raise ValueError('cross-device control changed')
        else:raise ValueError('unknown benchmark control')
    if len({(i['execution']['query_id'],i['execution']['audio_asset']['source_audio_sha256']) for i in ordinary})!=len(ordinary):raise ValueError('duplicate ordinary unit')
    expected={(e['query_id'],e['split'],e['candidate_id'],e['audio_sha256'],e['query_text']) for e in plan['inventory']}
    actual={(i['execution']['query_id'],i['execution']['split'],i['execution']['candidate_id'],i['execution']['audio_asset']['source_audio_sha256'],i['execution']['query_text']) for i in ordinary}
    if actual!=expected or len(expected)!=len(ordinary):raise ValueError('benchmark inventory changed')
    if len(plan['items'])-len(ordinary)!=10:raise ValueError('cross-device controls missing')
    if {i['execution']['query_id'] for i in plan['items'] if i['control']=='cross_device'}!=set(plan['allowed_queries']):raise ValueError('cross-device query coverage changed')
    for slot in plan['slots']:
        if slot['split']!=plan['protocol']['benchmark']['query_splits'].get(slot['query_id']) or slot['status'] not in ('ready','empty','input_limit','withheld_split_overlap'):
            raise ValueError('ranked slot scope/status changed')
        if slot['status']=='ready':
            item=items.get(slot['unit_id'])
            if not item or item['control']!='ordinary' or item['execution']['query_id']!=slot['query_id'] or item['execution']['candidate_id']!=slot['candidate_id']:raise ValueError('private membership changed')
        elif slot['unit_id'] is not None:raise ValueError('excluded slot exposed to model')
    if {s['unit_id'] for s in plan['slots'] if s['status']=='ready'}!={i['unit_id'] for i in ordinary}:
        raise ValueError('unranked inference request')


def aggregate_slots(slots,labels,systems=('A','B','D')):
    totals={s:Counter() for s in systems};perquery=defaultdict(lambda:{s:Counter() for s in systems})
    for slot in slots:
        label=labels.get(slot['unit_id']) if slot['status']=='ready' else None
        for counts in (totals[slot['system']],perquery[slot['query_id']][slot['system']]):
            counts['ranked_slots']+=1
            counts['source_'+slot['status']]+=1
            counts[label or 'unassessed']+=1
    def preferred(rows):
        best=max((v.get('strong_match',0),v.get('partial_match',0)) for v in rows.values())
        return [s for s,v in rows.items() if (v.get('strong_match',0),v.get('partial_match',0))==best]
    winners=preferred(totals);queries={q:dict(counts={s:dict(v) for s,v in rows.items()},winners=preferred(rows)) for q,rows in sorted(perquery.items())}
    wins=Counter();ties=Counter()
    for q in queries.values():
        for s in q['winners']:(wins if len(q['winners'])==1 else ties)[s]+=1
    return dict(totals={s:dict(v) for s,v in totals.items()},per_query=queries,winners=winners,
        unique_query_wins={s:wins[s] for s in systems},tied_query_wins={s:ties[s] for s in systems},
        preference_rule='most strong matches across fixed ranked slots, then most partial matches; exact ties retained')


def summarize_benchmark(plan,configs,base):
    validate_benchmark(plan,configs);labels={};records={};evidence={};missing=[];failures=[]
    for item in plan['items']:
        c=configs[item['device']];req=restore_request(item['execution'],BenchmarkRequest);key=request_key(req,c)
        path=Path(base)/'workers'/item['device'].replace(':','-')/'runs'/(key+'.json')
        if not path.exists():missing.append(item['unit_id']);continue
        r=json.loads(path.read_text());verify_seal(r)
        if r['config_sha256']!=plan['config_sha256'][item['device']] or request_key(restore_request(r['request'],BenchmarkRequest),c)!=key:raise ValueError('worker evidence changed')
        if r['state'] not in ('complete','failed'):missing.append(item['unit_id']);continue
        records[item['unit_id']]=r;evidence[item['unit_id']]=dict(device=item['device'],cache_key=key,file_sha256=sha256_file(path))
        for a in r['attempts']:
            if a['response'] is not None and parse_response(a['raw_response']).model_dump(mode='json')!=a['response']:raise ValueError('raw label mismatch')
        last=r['attempts'][-1]
        if r['state']=='complete':labels[item['unit_id']]=last['response']['label']
        else:failures.append(item['unit_id'])
        if r['state']=='complete' and last['usage'].get('device')!=item['device']:raise ValueError('actual runtime device mismatch')
    cross=[i for i in plan['items'] if i['control']=='cross_device']
    stable=metric(sum(i['unit_id'] in labels and i['reference'] in labels and labels[i['unit_id']]==labels[i['reference']] for i in cross),10,.9)
    result=aggregate_slots(plan['slots'],labels,plan['systems']);status='pending' if missing or failures else 'complete-exploratory' if stable['passed'] else 'unstable-device-preference'
    ordinary=[i for i in plan['items'] if i['control']=='ordinary'];attempts=[a for r in records.values() for a in r['attempts']]
    perdevice={}
    for d in plan['devices']:
        aa=[a for i in plan['items'] if i['device']==d and i['unit_id'] in records for a in records[i['unit_id']]['attempts']]
        perdevice[d]=dict(terminal=sum(i['device']==d and i['unit_id'] in records for i in plan['items']),provider_attempts=sum(a['usage'].get('provider_attempted') is True for a in aa),
            generation_seconds=sum(a['usage'].get('generation_seconds',0) for a in aa),model_load_seconds=sum(a['usage'].get('load_seconds',0) for a in aa),format_setup_seconds=sum(a['usage'].get('format_setup_seconds',0) for a in aa),
            input_tokens=sum(a['usage'].get('input_tokens',0) for a in aa),output_tokens=sum(a['usage'].get('output_tokens',0) for a in aa),peak_vram_bytes=max((a['usage'].get('peak_vram_bytes',0) for a in aa),default=0))
    useful=any(v.get('strong_match',0)+v.get('partial_match',0)>0 for v in result['totals'].values())
    return sealed(dict(status=status,task='default-simple-moss-benchmark',final_authorized=False,human_observations=0,human_agreement=None,semantic_validity='unvalidated',
        model_preference=result['winners'] if status=='complete-exploratory' and useful else [],aggregate=result,cross_device_consistency=stable,
        ranked_slots=len(plan['slots']),ordinary_units=len(ordinary),scheduled_generations=len(plan['items']),terminal_manifests=len(records),
        missing=missing,failed=failures,insufficient=sum(labels.get(i['unit_id'])=='insufficient_evidence' for i in ordinary),
        per_device=perdevice,provider_attempts=sum(a['usage'].get('provider_attempted') is True for a in attempts),unknown_attempts=sum(a['usage'].get('provider_attempted') is None for a in attempts),
        plan_sha256=plan['sha256'],protocol_sha256=plan['protocol_sha256'],pool_sha256=plan['pool_sha256'],config_sha256=plan['config_sha256'],evidence=evidence,
        api_charge=0,total_monetary_cost=None,unmeasured_costs=['hardware','electricity']))
