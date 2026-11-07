"""Independent raw-label and ranked-slot recount of exploratory MOSS preference."""
from collections import Counter,defaultdict
from fractions import Fraction
import json
from pathlib import Path

from .benchmark import BenchmarkRequest,validate_benchmark
from .contracts import RunConfig
from .simple import parse_response,restore_request,request_key
from .study import verify_seal


def verify_artifact(path):
    b=json.loads(Path(path).read_text());verify_seal(b);p=b['plan'];s=b['summary'];verify_seal(p);verify_seal(s)
    configs={d:RunConfig.model_validate(c) for d,c in b['configs'].items()};validate_benchmark(p,configs)
    assert s['plan_sha256']==b['original_plan_sha256'] and s['final_authorized'] is False
    labels={};missing=[];failed=[];raw=0;perdevice=Counter()
    for item in p['items']:
        unit=item['unit_id'];c=configs[item['device']]
        if unit not in b['manifests']:missing.append(unit);continue
        outer=b['manifests'][unit];m=outer['manifest'];verify_seal(m)
        assert outer['original_file_sha256']==s['evidence'][unit]['file_sha256']
        req=restore_request(m['request'],BenchmarkRequest)
        assert request_key(req,c)==s['evidence'][unit]['cache_key'] and m['config_sha256']==p['config_sha256'][item['device']]
        assert request_key(req,c)==request_key(restore_request(item['execution'],BenchmarkRequest),c)
        for attempt in m['attempts']:
            if attempt['response'] is not None:
                assert parse_response(attempt['raw_response']).model_dump(mode='json')==attempt['response'];raw+=1
        if m['state']=='complete':
            last=m['attempts'][-1];assert last['usage']['device']==item['device'];labels[unit]=last['response']['label'];perdevice[item['device']]+=1
        else:failed.append(unit)
    rows={system:Counter() for system in p['systems']};queries=defaultdict(lambda:{system:Counter() for system in p['systems']})
    for slot in p['slots']:
        value=labels.get(slot['unit_id']) if slot['status']=='ready' else None
        for r in [rows[slot['system']],queries[slot['query_id']][slot['system']]]:
            r['ranked_slots']+=1;r['source_'+slot['status']]+=1;r[value or 'unassessed']+=1
    assert {k:dict(v) for k,v in rows.items()}==s['aggregate']['totals']
    def winners(values):
        order=sorted(values,key=lambda k:(values[k].get('strong_match',0),values[k].get('partial_match',0)),reverse=True)
        best=(values[order[0]].get('strong_match',0),values[order[0]].get('partial_match',0))
        return sorted(k for k in values if (values[k].get('strong_match',0),values[k].get('partial_match',0))==best)
    global_winners=winners(rows);assert global_winners==s['aggregate']['winners']
    for q,values in queries.items():
        assert {k:dict(v) for k,v in values.items()}==s['aggregate']['per_query'][q]['counts']
        assert winners(values)==s['aggregate']['per_query'][q]['winners']
    unique=Counter();tied=Counter()
    for values in queries.values():
        found=winners(values)
        for system in found:(unique if len(found)==1 else tied)[system]+=1
    assert {k:unique[k] for k in p['systems']}==s['aggregate']['unique_query_wins']
    assert {k:tied[k] for k in p['systems']}==s['aggregate']['tied_query_wins']
    cross=[i for i in p['items'] if i['control']=='cross_device'];n=sum(i['unit_id'] in labels and i['reference'] in labels and labels[i['unit_id']]==labels[i['reference']] for i in cross)
    passed=Fraction(n,10)>=Fraction('0.9');assert (n,10,passed)==(s['cross_device_consistency']['numerator'],s['cross_device_consistency']['denominator'],s['cross_device_consistency']['passed'])
    assert sorted(missing)==sorted(s['missing']) and sorted(failed)==sorted(s['failed'])
    status='pending' if missing or failed else 'complete-exploratory' if passed else 'unstable-device-preference';assert status==s['status']
    useful=any(v.get('strong_match',0)+v.get('partial_match',0)>0 for v in rows.values())
    assert s['model_preference']==(global_winners if status=='complete-exploratory' and useful else [])
    assert s['human_observations']==0 and s['human_agreement'] is None and s['semantic_validity']=='unvalidated'
    return dict(raw_responses_checked=raw,ranked_slots_recomputed=len(p['slots']),cross_device_consistency=[n,10],per_device_completed=dict(perdevice),model_preference=s['model_preference'],status=status,final_authorized=False)
