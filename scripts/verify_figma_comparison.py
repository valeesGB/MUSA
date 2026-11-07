#!/usr/bin/env python3
"""Independent raw-response recount; does not call the comparison summarizer."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.study import verify_seal
from musa.judging.simple import parse_response


def verify(path):
    bundle=json.loads(Path(path).read_text());verify_seal(bundle)
    plan=bundle['plan'];summary=bundle['summary'];verify_seal(plan);verify_seal(summary)
    assert plan['final_authorized'] is False and summary['final_authorized'] is False
    labels={};failed=[];missing=[];resources=Counter();devices=defaultdict(Counter)
    for item in plan['items']:
        unit=item['unit_id'];m=bundle['manifests'].get(unit)
        if m is None:missing.append(unit);continue
        verify_seal(m)
        for a in m['attempts']:
            if a['response'] is not None:assert parse_response(a['raw_response']).model_dump(mode='json')==a['response']
            for field in ['generation_seconds','load_seconds','format_setup_seconds','input_tokens','output_tokens']:
                value=a['usage'].get(field,0);resources[field]+=value;devices[item['device']][field]+=value
            devices[item['device']]['provider_attempts']+=int(a['usage'].get('provider_attempted') is True)
            devices[item['device']]['peak_vram_bytes']=max(devices[item['device']]['peak_vram_bytes'],a['usage'].get('peak_vram_bytes',0))
        if m['state']=='complete':labels[unit]=json.loads(m['attempts'][-1]['raw_response'])['label']
        else:failed.append(unit)
    rows={s:Counter() for s in plan['systems']};queries=defaultdict(lambda:{s:Counter() for s in plan['systems']})
    for slot in plan['slots']:
        assert slot['split'] in ('development','pilot')
        label=labels.get(slot['unit_id']) if slot['status']=='ready' else None
        for counts in (rows[slot['system']],queries[slot['query_id']][slot['system']]):
            counts['ranked_slots']+=1;counts['source_'+slot['status']]+=1;counts[label or 'unassessed']+=1
    assert {s:dict(c) for s,c in rows.items()}==summary['aggregate']['totals']
    def winners(rows):
        best=max((c['strong_match'],c['partial_match']) for c in rows.values())
        return [s for s,c in rows.items() if (c['strong_match'],c['partial_match'])==best]
    assert winners(rows)==summary['aggregate']['winners']
    assert dict(resources)==summary['resources']
    assert {d:dict(c) for d,c in devices.items()}==summary['per_device']
    for system,counts in rows.items():
        assessed=50-counts['unassessed'];strong=counts['strong_match']
        assert summary['conditional'][system]==dict(assessed=assessed,strong=strong,strong_assessed_rate=strong/assessed if assessed else None)
    for q,counts in queries.items():
        assert {s:dict(c) for s,c in counts.items()}==summary['aggregate']['per_query'][q]['counts']
        assert winners(counts)==summary['aggregate']['per_query'][q]['winners']
    unique=Counter();shared=Counter()
    for counts in queries.values():
        selected=winners(counts)
        for system in selected:(unique if len(selected)==1 else shared)[system]+=1
    assert {s:unique[s] for s in plan['systems']}==summary['aggregate']['unique_query_wins']
    assert {s:shared[s] for s in plan['systems']}==summary['aggregate']['tied_query_wins']
    n=sum(i['unit_id'] in labels and labels[i['unit_id']]==labels.get(i['reference']) for i in plan['items'] if i['control']=='cross_device')
    assert summary['cross_device']==[n,10]
    assert sorted(missing)==sorted(summary['missing']) and sorted(failed)==sorted(summary['failed'])
    preference=winners(rows) if not missing and not failed and n>=9 else []
    assert summary['preference']==preference
    return dict(ranked_slots=len(plan['slots']),fresh_labels=len(labels),cross_device=[n,10],preference=preference,independent_recount=True)


if __name__=='__main__':print(json.dumps(verify(sys.argv[1]),indent=2))
