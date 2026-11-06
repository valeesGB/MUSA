#!/usr/bin/env python3
"""Bounded frozen development pointwise/pairwise local smoke; no pilot tuning."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.flamingo import CANDIDATES, FlamingoAdapter, build_flamingo_config
from musa.judging.contracts import ExecutionInput,JudgeCandidate,JudgeQuery,JudgeRequest,text_sha256
from musa.judging.protocol import load_protocol,sha256_file
from musa.judging.runner import Runner,atomic_json,prepare_audio


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate',choices=sorted(CANDIDATES),required=True)
    parser.add_argument('--pool',type=Path,required=True)
    parser.add_argument('--protocol-dir',type=Path,default=Path('benchmarks/judges/v1.1'))
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--device',default='cuda:1')
    args=parser.parse_args()
    protocol=load_protocol(args.protocol_dir)
    pool=json.loads(args.pool.read_text())
    query_id=protocol['splits']['development'][0]
    candidates=sorted([c for c in pool['candidates'] if c['split']=='development' and c['query_id']==query_id],key=lambda c:c['candidate_id'])
    if len(candidates)<2:
        raise ValueError('development query requires two eligible opaque candidates')
    config=build_flamingo_config(args.candidate,args.protocol_dir,device=args.device)
    adapter=FlamingoAdapter(args.candidate,device=args.device)
    runner=Runner(args.output/'runs')
    receipts=[]
    for mode,count in [('pointwise',1),('pairwise',2)]:
        chosen=candidates[:count]
        query=JudgeQuery.model_validate(chosen[0]['query'])
        if any(c['query']!=chosen[0]['query'] for c in chosen):
            raise ValueError('pairwise query mismatch')
        request=JudgeRequest(request_id='development-smoke-'+mode,presentation_id='smoke-'+mode,
            family='local_audio',mode=mode,query=query,candidates=[JudgeCandidate(candidate_id=c['candidate_id']) for c in chosen])
        assets=[prepare_audio(c['candidate_id'],args.pool.parent/c['audio_ref'],c['audio_sha256'],args.output/'processed') for c in chosen]
        execution=ExecutionInput(request=request,audio_assets=assets)
        manifest=runner.run(execution,config,adapter)
        resumed=runner.run(execution,config,adapter)
        assert resumed == manifest, "resume changed terminal manifest"
        last=manifest.attempts[-1]
        receipts.append(dict(resume_unchanged=True,mode=mode,query_id=query_id,state=manifest.state,cache_key=manifest.cache_key,
            candidate_ids=[c['candidate_id'] for c in chosen],source_audio_sha256=[a.source_audio_sha256 for a in assets],
            processed_audio_sha256=[a.processed_audio_sha256 for a in assets],attempt_count=len(manifest.attempts),
            status=last.judgment.status if last.judgment else None,error_code=last.error.code if last.error else None,
            raw_response_sha256=text_sha256(last.raw_response) if last.raw_response is not None else None,usage=last.usage,
            latency_seconds=last.latency_seconds,manifest_sha256=sha256_file(args.output/'runs'/f'{manifest.cache_key}.json')))
        print(json.dumps(receipts[-1]),flush=True)
    receipt=dict(schema_version='1.0.0',state='recorded observations',split='development',
        scope='One pointwise and one pairwise frozen smoke; no prompt changes or pilot/final judging.',
        config=config.model_dump(mode='json'),pool_sha256=sha256_file(args.pool),results=receipts)
    atomic_json(args.output/'receipt.json',receipt)
    return 1 if any(row['state'] != 'complete' for row in receipts) else 0


if __name__=='__main__':
    sys.exit(main())
