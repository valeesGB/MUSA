#!/usr/bin/env python3
"""Run/resume a preserved study plan, enforcing final go and frozen identities."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.configuration import validate_runtime_config
from musa.judging.contracts import ExecutionInput, RunConfig, digest
from musa.judging.runner import Runner


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/v1'))
    p.add_argument('--device',default='cuda:0')
    p.add_argument('--go-receipt',type=Path)
    p.add_argument('--max-new',type=int)
    a=p.parse_args()
    plan=json.loads(a.plan.read_text())
    config=RunConfig.model_validate_json(a.config.read_text())
    if digest({k:v for k,v in plan.items() if k!='sha256'})!=plan['sha256']:
        raise ValueError('study plan integrity mismatch')
    if plan['config_sha256']!=digest(config.model_dump(mode='json')):
        raise ValueError('study plan configuration mismatch')
    validate_runtime_config(config,a.protocol,device=a.device)
    if plan['split']=='final':
        if not a.go_receipt:
            p.error('final judging requires a verified pilot go receipt')
        from musa.judging.study import validate_final_gate
        validate_final_gate(plan,json.loads(a.go_receipt.read_text()),config)
    if config.family=='local_audio':
        from musa.judging.local import LocalAudioAdapter
        from musa.judging.qwen_runtime import QwenRuntime
        adapter=LocalAudioAdapter(QwenRuntime(config.model_id,config.model_revision,a.device))
    elif config.family=='caption_text':
        from musa.judging.caption import TextCaptionAdapter
        from musa.judging.qwen_runtime import QwenRuntime
        adapter=TextCaptionAdapter(QwenRuntime(config.model_id,config.model_revision,a.device))
    else:
        from musa.judging.hosted import GeminiAdapter
        adapter=GeminiAdapter()
        import os
        if not os.environ.get('GEMINI_API_KEY') or adapter._evidence(config) is None:
            raise ValueError('hosted resource pending: credentials or exact-model free-access evidence unavailable')
    runner=Runner(a.output_dir)
    new=0
    for item in plan['items']:
        if item.get('execution') is None:
            continue
        execution=ExecutionInput.model_validate(item['execution'])
        from musa.judging.contracts import cache_key
        cached=(a.output_dir/f'{cache_key(execution,config)}.json').is_file()
        if a.max_new is not None and not cached and new>=a.max_new:
            break
        manifest=runner.run(execution,config,adapter)
        new+=not cached
        print(json.dumps({'unit_id':item['unit_id'],'control':item['control'],'state':manifest.state,
                          'attempts':len(manifest.attempts),'cache_key':manifest.cache_key}),flush=True)
    return 0


if __name__=='__main__':
    raise SystemExit(main())
