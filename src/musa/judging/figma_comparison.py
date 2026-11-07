"""Versioned FIGMA/A/B/D comparison, fresh blinded labels and union quarantine."""
from collections import Counter
import json
from pathlib import Path

from .benchmark import BenchmarkRequest, aggregate_slots
from .contracts import digest
from .pools import inspect_audio
from .protocol import sha256_file
from .runner import prepare_audio
from .simple import build_simple_config, restore_request, request_key, parse_response
from .study import sealed, verify_seal

SYSTEMS=['A','B','D','FIGMA']
PROTOCOL=Path('docs/evaluation/figma-retrieval-v1.md')
SIMPLE=Path('benchmarks/judges/simple-v2.1')


def config(device):
    c=build_simple_config('moss',SIMPLE,device=device)
    return c.model_copy(update={'environment':dict(c.environment,
        task_mode='figma-comparison-v1-fresh-all',
        comparison_protocol_sha256=sha256_file(PROTOCOL),
        comparison_source_sha256=sha256_file(Path(__file__)),
        execution_cli_sha256=sha256_file(Path('scripts/compare_figma.py')))})


def union_slots(old_slots,figma,query_splits):
    slots=[dict(s) for s in old_slots if s['split'] in ('development','pilot')]
    if {s['query_id'] for s in slots}!=set(query_splits):raise ValueError('old non-final scope changed')
    queries={q['query_id']:q for q in figma['queries']}
    if set(queries)!=set(query_splits):raise ValueError('FIGMA final/incomplete scope')
    for q,item in queries.items():
        if item['split']!=query_splits[q]:raise ValueError('query split changed')
        for slot in item['slots']:
            slots.append(dict(slot,query_id=q,split=item['split'],system='FIGMA',status='ready'))
    counts=Counter((s['query_id'],s['system']) for s in slots)
    if counts!={ (q,s):5 for q in query_splits for s in SYSTEMS}:raise ValueError('fixed slot coverage changed')
    for q,s in counts:
        if sorted(x['rank'] for x in slots if (x['query_id'],x['system'])==(q,s))!=[1,2,3,4,5]:raise ValueError('rank identity changed')
    owners={}
    for s in sorted(slots,key=lambda s:0 if s['split']=='development' else 1):
        if s.get('audio_sha256'):owners.setdefault(s['audio_sha256'],s['split'])
    for s in slots:
        if s['split']!=query_splits[s['query_id']]:raise ValueError('final/split leakage')
        if s.get('audio_sha256'):
            s['owner_split']=owners[s['audio_sha256']]
            if s['split']!=s['owner_split']:s['status']='withheld_split_overlap'
            elif s['status']=='withheld_split_overlap':raise ValueError('old ownership unexpectedly released')
        s['unit_id']=None
    return slots


def prepare(base,figma_path,old_private,old_plan):
    base=Path(base)
    old=json.loads(Path(old_plan).read_text());verify_seal(old)
    splits=old['protocol']['benchmark']['query_splits']
    figma=json.loads(Path(figma_path).read_text())
    slots=union_slots(json.loads(Path(old_private).read_text())['slots'],figma,splits)
    texts={e['query_id']:e['query_text'] for e in old['inventory']}
    if any(q['text']!=texts[q['query_id']] for q in figma['queries']):raise ValueError('query text changed')
    units={};items=[]
    for s in sorted(slots,key=lambda s:(s['query_id'],s.get('audio_sha256',''),s['system'],s['rank'])):
        if s['status'] in ('empty','withheld_split_overlap'):continue
        details,raw=inspect_audio(Path(s['audio_path']),s['audio_sha256'])
        s['status']=details['status']
        if s['status']!='ready':continue
        identity=(s['query_id'],s['audio_sha256'])
        unit='fc-'+digest(identity)[:24];s['unit_id']=unit
        if unit in units:continue
        cid='c-'+digest(identity)[:24]
        asset=prepare_audio(cid,Path(s['audio_path']),s['audio_sha256'],base/'processed')
        if asset.status!='ready':raise ValueError('judge preprocessing failure')
        req=BenchmarkRequest(request_id=unit,query_id=s['query_id'],split=s['split'],candidate_id=cid,query_text=texts[s['query_id']],audio_asset=asset)
        item=dict(unit_id=unit,device=['cuda:0','cuda:1'][len(items)%2],control='ordinary',reference=None,execution=req.model_dump(mode='json'))
        units[unit]=item;items.append(item)
    for q in sorted(splits):
        original=next(i for i in items if i['control']=='ordinary' and i['execution']['query_id']==q)
        req=restore_request(original['execution'],BenchmarkRequest).model_copy(update={'request_id':original['unit_id']+'-cross','presentation_id':'cross-device'})
        items.append(dict(unit_id=req.request_id,device='cuda:1' if original['device']=='cuda:0' else 'cuda:0',control='cross_device',reference=original['unit_id'],execution=req.model_dump(mode='json')))
    configs={d:config(d) for d in ('cuda:0','cuda:1')}
    plan=sealed(dict(kind='figma-comparison-v1',final_authorized=False,systems=SYSTEMS,query_splits=splits,
        protocol_sha256=sha256_file(PROTOCOL),retrieval_sha256=sha256_file(Path(figma_path)),old_plan_sha256=old['sha256'],
        old_private_sha256=sha256_file(Path(old_private)),slots=slots,items=items,
        config_sha256={d:digest(c.model_dump(mode='json')) for d,c in configs.items()},
        label_policy='fresh all systems; no old labels reused; union ownership',
        queries=texts))
    validate(plan,configs);return plan,configs


def validate(plan,configs):
    verify_seal(plan)
    expected=json.loads((SIMPLE/'protocol.json').read_text())['benchmark']['query_splits']
    if plan['query_splits']!=expected or plan['systems']!=SYSTEMS or plan['final_authorized'] is not False:raise ValueError('comparison scope changed')
    if plan['protocol_sha256']!=sha256_file(PROTOCOL):raise ValueError('protocol changed')
    if set(configs)!={'cuda:0','cuda:1'}:raise ValueError('device scope changed')
    for d,c in configs.items():
        if digest(c.model_dump(mode='json'))!=plan['config_sha256'][d]:raise ValueError('config changed')
    counts=Counter((s['query_id'],s['system']) for s in plan['slots'])
    if counts!={(q,s):5 for q in expected for s in SYSTEMS}:raise ValueError('slot coverage changed')
    for q,s in counts:
        if sorted(x['rank'] for x in plan['slots'] if (x['query_id'],x['system'])==(q,s))!=[1,2,3,4,5]:raise ValueError('rank order changed')
    units={i['unit_id']:i for i in plan['items']}
    if len(units)!=len(plan['items']):raise ValueError('duplicate unit')
    for i in plan['items']:
        r=restore_request(i['execution'],BenchmarkRequest)
        if r.query_id not in expected or r.split!=expected[r.query_id] or r.query_text!=plan['queries'][r.query_id]:raise ValueError('final/query leakage')
        if i['control']=='cross_device':
            original=units[i['reference']]
            a=restore_request(original['execution'],BenchmarkRequest)
            if original['control']!='ordinary' or a.query_id!=r.query_id or original['device']==i['device'] or a.query_text!=r.query_text or a.audio_asset.processed_audio_sha256!=r.audio_asset.processed_audio_sha256:raise ValueError('invalid cross control')
        elif i['control']!='ordinary':raise ValueError('invalid control')
    owners={}
    for slot in sorted(plan['slots'],key=lambda x:0 if x['split']=='development' else 1):
        if slot.get('audio_sha256'):owners.setdefault(slot['audio_sha256'],slot['split'])
    for s in plan['slots']:
        if s.get('audio_sha256') and (s['owner_split']!=owners[s['audio_sha256']] or (s['split']!=s['owner_split'] and s['status']!='withheld_split_overlap')):raise ValueError('union quarantine changed')
        if s['split']!=expected[s['query_id']]:raise ValueError('split changed')
        if s['status']=='ready':
            i=units[s['unit_id']];r=i['execution']
            if i['control']!='ordinary' or r['query_id']!=s['query_id'] or r['audio_asset']['source_audio_sha256']!=s['audio_sha256'] or s['owner_split']!=s['split']:raise ValueError('slot membership changed')
        elif s['unit_id'] is not None or s['status'] not in ('empty','input_limit','withheld_split_overlap','missing_audio','corrupt_audio'):raise ValueError('excluded request')
    ordinary=[i for i in plan['items'] if i['control']=='ordinary']
    if len({(i['execution']['query_id'],i['execution']['audio_asset']['source_audio_sha256']) for i in ordinary})!=len(ordinary):raise ValueError('duplicate ordinary request')
    if {s['unit_id'] for s in plan['slots'] if s['status']=='ready'}!={i['unit_id'] for i in ordinary}:raise ValueError('unranked inference request')
    if Counter(i['execution']['query_id'] for i in plan['items'] if i['control']=='cross_device')!=Counter({q:1 for q in expected}):raise ValueError('cross controls missing')


def summarize(plan,configs,manifests):
    validate(plan,configs);labels={};missing=[];failed=[];resources=Counter();perdevice={d:Counter() for d in configs}
    for i in plan['items']:
        m=manifests.get(i['unit_id'])
        if m is None:missing.append(i['unit_id']);continue
        verify_seal(m);c=configs[i['device']]
        if m['config_sha256']!=digest(c.model_dump(mode='json')) or request_key(restore_request(m['request'],BenchmarkRequest),c)!=request_key(restore_request(i['execution'],BenchmarkRequest),c):raise ValueError('manifest provenance changed')
        for a in m['attempts']:
            if a['response'] is not None and parse_response(a['raw_response']).model_dump(mode='json')!=a['response']:raise ValueError('raw response changed')
            for k in ('generation_seconds','load_seconds','format_setup_seconds','input_tokens','output_tokens'):
                resources[k]+=a['usage'].get(k,0);perdevice[i['device']][k]+=a['usage'].get(k,0)
            perdevice[i['device']]['peak_vram_bytes']=max(perdevice[i['device']]['peak_vram_bytes'],a['usage'].get('peak_vram_bytes',0))
            perdevice[i['device']]['provider_attempts']+=int(a['usage'].get('provider_attempted') is True)
        if m['state']=='complete':
            a=m['attempts'][-1]
            if a['usage']['device']!=i['device']:raise ValueError('actual device mismatch')
            labels[i['unit_id']]=a['response']['label']
        else:failed.append(i['unit_id'])
    cross=[i for i in plan['items'] if i['control']=='cross_device']
    n=sum(i['unit_id'] in labels and labels[i['unit_id']]==labels.get(i['reference']) for i in cross)
    aggregate=aggregate_slots(plan['slots'],labels,SYSTEMS)
    status='pending' if missing or failed else 'complete-exploratory' if n>=9 else 'unstable-device-preference'
    conditional={}
    for system,c in aggregate['totals'].items():
        assessed=c['ranked_slots']-c.get('unassessed',0)
        conditional[system]=dict(assessed=assessed,strong=c.get('strong_match',0),strong_assessed_rate=c.get('strong_match',0)/assessed if assessed else None)
    return sealed(dict(status=status,aggregate=aggregate,conditional=conditional,cross_device=[n,10],missing=missing,failed=failed,
        preference=aggregate['winners'] if status=='complete-exploratory' else [],resources=dict(resources),per_device={d:dict(v) for d,v in perdevice.items()},fresh_labels=len(labels),reused_labels=0,
        final_authorized=False,human_observations=0,semantic_validity='unvalidated',api_charge=0))
