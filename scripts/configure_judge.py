#!/usr/bin/env python3
"""Write a frozen-protocol judge configuration in the actual inference environment."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.configuration import build_config
from musa.judging.runner import atomic_json


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--family',required=True,choices=['local_audio','caption_text','hosted_audio'])
    p.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/v1'))
    p.add_argument('--device',default='cuda:0')
    p.add_argument('--caption-generation',action='store_true')
    p.add_argument('--minimum-request-interval-seconds', type=float, help='Record a hosted presentation pacing floor and exact execution CLI identity')
    p.add_argument('--zero-charge-evidence', type=Path, help='Existing exact-model private free-access evidence for hosted configuration')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.caption_generation and a.family!='local_audio':
        p.error('caption generation config must use local_audio')
    config=build_config(a.family,a.protocol,device=a.device,caption_generation=a.caption_generation)
    if a.minimum_request_interval_seconds is not None:
        import math
        from musa.judging.protocol import sha256_file
        if a.family != 'hosted_audio' or not math.isfinite(a.minimum_request_interval_seconds) or a.minimum_request_interval_seconds < 0:
            p.error('hosted request interval must be finite and nonnegative')
        config.environment.update(minimum_request_interval_seconds=a.minimum_request_interval_seconds,
            execution_cli_sha256=sha256_file(Path(__file__).with_name('run_judges.py')))
    if a.zero_charge_evidence:
        if a.family != 'hosted_audio':
            p.error('free-access evidence applies only to hosted_audio')
        import os
        from musa.judging.protocol import sha256_file
        from musa.judging.hosted import GeminiAdapter
        evidence = a.zero_charge_evidence.expanduser().resolve()
        config.environment.update(provider_project_id=os.environ['GOOGLE_CLOUD_PROJECT'],
            zero_charge_evidence_path=str(evidence), zero_charge_evidence_sha256=sha256_file(evidence))
        if GeminiAdapter()._evidence(config) is None:
            p.error('matching reviewed zero-charge evidence unavailable')
    atomic_json(a.output,config.model_dump(mode='json'))
    print(a.output)


if __name__=='__main__':
    main()
