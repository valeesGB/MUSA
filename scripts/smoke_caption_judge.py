#!/usr/bin/env python3
"""Replay a preserved independent development caption with pointwise/pairwise judging."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.caption import TextCaptionAdapter
from musa.judging.configuration import build_config
from musa.judging.contracts import ExecutionInput,JudgeQuery,text_sha256
from musa.judging.qwen_runtime import QwenRuntime
from musa.judging.runner import Runner,atomic_json
from musa.judging.protocol import load_protocol,sha256_file


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input-manifest',type=Path,required=True)
    p.add_argument('--pool',type=Path,default=Path('output/judges/v1/pools/pool.json'))
    p.add_argument('--protocol-dir',type=Path,default=Path('benchmarks/judges/v1.1'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--device',default='cuda:1')
    args=p.parse_args()
    protocol=load_protocol(args.protocol_dir)
    original=Runner.load(args.input_manifest).execution
    if original.request.family!='caption_text' or original.request.mode!='pointwise':
        raise ValueError('preserved pointwise caption input required')
    pool=json.loads(args.pool.read_text())
    if not any(u['split']=='development' and u['query_id'] in protocol['splits']['development']
               and u['audio_sha256']==original.audio_assets[0].source_audio_sha256
               and JudgeQuery.model_validate(u['query'])==original.request.query for u in pool['candidates']):
        raise ValueError('caption/query/audio must match a development pool unit')
    config=build_config('caption_text',args.protocol_dir,device=args.device)
    adapter=TextCaptionAdapter(QwenRuntime(config.model_id,config.model_revision,args.device))
    runner=Runner(args.output/'runs')
    results=[]
    for mode in ('pointwise','pairwise'):
        data=original.model_dump(mode='json')
        data['request'].update(request_id='structured-caption-smoke-'+mode,presentation_id='0',mode=mode)
        if mode=='pairwise':
            cid=data['request']['candidates'][0]['candidate_id']+'-second'
            for values in (data['request']['candidates'],data['audio_assets'],data['captions']):
                values.append(dict(values[0],candidate_id=cid))
        execution=ExecutionInput.model_validate(data)
        manifest=runner.run(execution,config,adapter)
        a=manifest.attempts[-1]
        result=dict(mode=mode,state=manifest.state,cache_key=manifest.cache_key,
            manifest_sha256=sha256_file(args.output/'runs'/f'{manifest.cache_key}.json'),
            raw_response_sha256=text_sha256(a.raw_response) if a.raw_response is not None else None,
            status=a.judgment.status if a.judgment else None,error_code=a.error.code if a.error else None,
            attempt_count=len(manifest.attempts),latency_seconds=a.latency_seconds,usage=a.usage)
        results.append(result)
        print(json.dumps(result),flush=True)
    atomic_json(args.output/'receipt.json',dict(schema_version='1.0.0',split='development',
        scope='Preserved independent caption and identity pair; format smoke only, not reliability.',
        original_manifest_sha256=sha256_file(args.input_manifest),config=config.model_dump(mode='json'),results=results))


if __name__=='__main__':
    main()
