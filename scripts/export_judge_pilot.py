#!/usr/bin/env python3
"""Export sanitized pilot decisions, requests, raw responses and caption provenance."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.contracts import digest
from musa.judging.protocol import sha256_file
from musa.judging.runner import atomic_json


def sanitize(value):
    if isinstance(value,list): return [sanitize(v) for v in value]
    if isinstance(value,dict):
        return {k:sanitize(v) for k,v in value.items() if k not in {
            'path','fixture_path','protocol_dir','zero_charge_evidence_path','provider_project_id'}}
    return value


def export(base, output):
    plan=json.loads((base/'plan.json').read_text())
    summary=json.loads((base/'summary.json').read_text())
    evidence={}
    for filename,h in summary['evidence'].items():
        path=Path(filename)
        assert sha256_file(path)==h
        manifest=json.loads(path.read_text())['manifest']
        evidence[path.stem]=dict(original_file_sha256=h, execution=sanitize(manifest['execution']),
            state=manifest['state'],attempts=sanitize(manifest['attempts']))
    summary['evidence']={Path(k).stem:v for k,v in summary['evidence'].items()}
    original_summary_sha256=summary.pop('sha256')
    config=json.loads((base/'config.json').read_text())
    value=dict(original_summary_sha256=original_summary_sha256,
        original_plan_sha256=plan['sha256'],original_receipt_file_sha256=sha256_file(base/'receipt.json'),
        config=sanitize(config),summary=summary,plan=sanitize(plan),manifests=evidence)
    value['sha256']=digest(value)
    atomic_json(output,value)
    print(json.dumps(dict(output=str(output),sha256=value['sha256'],manifests=len(evidence))))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('family_dir',type=Path)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    export(a.family_dir,a.output)
