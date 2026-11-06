#!/usr/bin/env python3
"""Verify and export sanitized, immutable native development observations."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from export_judge_pilot import sanitize
from verify_judge_pilot import parse_raw
from musa.judging.contracts import JudgeRequest,digest
from musa.judging.protocol import sha256_file
from musa.judging.runner import atomic_json


def export(base,output):
    receipt=json.loads((base/'receipt.json').read_text())
    manifests=[]
    for path in sorted((base/'runs').glob('*.json')):
        envelope=json.loads(path.read_text());m=envelope['manifest']
        assert envelope['sha256']==digest(m),'manifest seal mismatch'
        assert m['config']==receipt['config'],'configuration mismatch'
        result=next(r for r in receipt['results'] if r['mode']==m['execution']['request']['mode'])
        assert result['manifest_sha256']==sha256_file(path),'receipt/manifest mismatch'
        request=JudgeRequest.model_validate(m['execution']['request'])
        checks=[]
        for attempt in m['attempts']:
            raw=attempt.get('raw_response')
            valid=False
            if raw:
                try:
                    parse_raw(raw,request,receipt['config']['decoding'].get('output_format'))
                    valid=True
                except ValueError:pass
            if attempt.get('error') and attempt['error']['code']=='malformed_output':
                assert not valid,'claimed malformed output is valid'
            if m['state']=='complete':assert valid,'completed output fails independent validation'
            checks.append(dict(raw_present=raw is not None,strict_output_valid=valid))
        manifests.append(dict(original_file_sha256=sha256_file(path),
            manifest=sanitize(m),independent_output_checks=checks))
    assert len(manifests)==len(receipt['results'])
    value=dict(kind='development-only',original_receipt_sha256=sha256_file(base/'receipt.json'),
        receipt=sanitize(receipt),manifests=manifests,human_observations=0,
        pilot_admitted=all(r['state']=='complete' for r in receipt['results']) and len(manifests)==2,
        monetary_cost=None,local_api_charge=0)
    value['sha256']=digest(value)
    atomic_json(output,value)
    print(json.dumps(dict(output=str(output),sha256=value['sha256'],pilot_admitted=value['pilot_admitted'])))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();export(a.base,a.output)
