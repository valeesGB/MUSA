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
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.caption_generation and a.family!='local_audio':
        p.error('caption generation config must use local_audio')
    config=build_config(a.family,a.protocol,device=a.device,caption_generation=a.caption_generation)
    atomic_json(a.output,config.model_dump(mode='json'))
    print(a.output)


if __name__=='__main__':
    main()
