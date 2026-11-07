#!/usr/bin/env python3
"""Run/resume a preserved study plan, enforcing final go and frozen identities."""
import argparse
import json
import math
import time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.configuration import validate_runtime_config
from musa.judging.contracts import ExecutionInput, RunConfig, digest
from musa.judging.runner import Runner, atomic_json


def validate_execution_policy(config, requested_interval):
    """Enforce the recorded pacing floor and optional exact execution CLI identity."""
    recorded = config.environment.get('minimum_request_interval_seconds', 0)
    for value in (recorded, requested_interval):
        if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
            raise ValueError('request interval must be finite and nonnegative')
    expected_cli = config.environment.get('execution_cli_sha256')
    if expected_cli:
        from musa.judging.protocol import sha256_file
        if sha256_file(Path(__file__)) != expected_cli:
            raise ValueError('execution CLI identity changed')
    return max(recorded, requested_interval)


def main():
    # Default operational entry point is the simpler MOSS benchmark. Explicit
    # archived plans retain the legacy schema/final-go enforcement below.
    explicit_plan=any(a=='--plan' or a.startswith('--plan=') for a in sys.argv[1:])
    if '--legacy' not in sys.argv and not explicit_plan:
        from benchmark_judges import main as benchmark_main
        return benchmark_main()
    if '--legacy' in sys.argv:sys.argv.remove('--legacy')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',type=Path,required=True)
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/v1'))
    p.add_argument('--device',default='cuda:0')
    p.add_argument('--go-receipt',type=Path)
    p.add_argument('--max-new',type=int)
    p.add_argument('--request-interval-seconds',type=float,default=0,
        help='Minimum spacing between presentation starts; cannot lower a recorded configuration floor')
    a=p.parse_args()
    plan=json.loads(a.plan.read_text())
    config=RunConfig.model_validate_json(a.config.read_text())
    if digest({k:v for k,v in plan.items() if k!='sha256'})!=plan['sha256']:
        raise ValueError('study plan integrity mismatch')
    if plan['config_sha256']!=digest(config.model_dump(mode='json')):
        raise ValueError('study plan configuration mismatch')
    validate_runtime_config(config,a.protocol,device=a.device)
    interval=validate_execution_policy(config,a.request_interval_seconds)
    if plan['split']=='final':
        if not a.go_receipt:
            p.error('final judging requires a verified pilot go receipt')
        from musa.judging.study import validate_final_gate
        validate_final_gate(plan,json.loads(a.go_receipt.read_text()),config)
    if config.family=='local_audio':
        from musa.judging.local import LocalAudioAdapter
        from musa.judging.qwen_runtime import QwenRuntime
        if config.environment.get('candidate_runtime') == 'qwen3_omni_moe':
            from musa.judging.omni import OmniAdapter
            adapter=OmniAdapter(device=a.device)
        elif config.environment.get('candidate_runtime') == 'qwen3_omni_instruct':
            from musa.judging.omni import InstructOmniAdapter
            adapter=InstructOmniAdapter(device=a.device)
        elif config.environment.get('candidate_runtime') == 'moss_music':
            from musa.judging.moss import MossAdapter
            adapter=MossAdapter(device=a.device)
        else:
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
        path=a.output_dir/f'{cache_key(execution,config)}.json'
        terminal=cached and Runner.load(path).state in ('complete','failed')
        if interval and not terminal:
            clock=a.output_dir/'.presentation-clock'
            if clock.exists():
                last=json.loads(clock.read_text())['started_unix_seconds']
                if type(last) not in (int,float) or not math.isfinite(last):
                    raise ValueError('invalid presentation pacing clock')
                time.sleep(max(0,interval-(time.time()-last)))
            atomic_json(clock,{'started_unix_seconds':time.time()})
        manifest=runner.run(execution,config,adapter)
        new+=not cached
        print(json.dumps({'unit_id':item['unit_id'],'control':item['control'],'state':manifest.state,
                          'attempts':len(manifest.attempts),'cache_key':manifest.cache_key}),flush=True)
    return 0


if __name__=='__main__':
    raise SystemExit(main())
