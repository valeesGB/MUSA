#!/usr/bin/env python3
"""Generate query-independent captions from an explicit permitted split pool."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))

from musa.judging.caption import CaptionCache
from musa.judging.contracts import RunConfig,digest,text_sha256
from musa.judging.protocol import load_protocol,sha256_file
from musa.judging.qwen_runtime import AUDIO_MODEL,AUDIO_REVISION,QwenRuntime
from musa.judging.runner import atomic_json,prepare_audio


def caption_config(protocol_dir: Path,root: Path,device: str) -> RunConfig:
    from musa.judging.configuration import build_config
    return build_config('local_audio',protocol_dir,caption_generation=True,repository=root,device=device)


def failed_caption_record(asset, config, cache, exc):
    """Keep failed generation attempts and their observed usage in the mapping."""
    identity = dict(source_audio_sha256=asset.source_audio_sha256,
                    processed_audio_sha256=asset.processed_audio_sha256,
                    config=config.model_dump(mode='json'))
    path = cache.directory / (digest(identity) + '.json')
    attempts = []
    if path.exists():
        envelope = json.loads(path.read_text())
        if digest(envelope['record']) != envelope['sha256']:
            raise ValueError('corrupt failed caption evidence')
        attempts = envelope['record'].get('attempts', [])
    usage = {name: sum(a.get('usage', {}).get(name, 0) for a in attempts)
             for name in ('input_tokens', 'output_tokens', 'generation_seconds', 'load_seconds')}
    return dict(state='failed', error=type(exc).__name__, attempts=attempts, usage=usage)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool',type=Path,required=True)
    parser.add_argument('--audio-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--protocol',type=Path,default=Path('benchmarks/judges/v1'))
    parser.add_argument('--split',choices=['development','pilot','final'],required=True)
    parser.add_argument('--device',default='cuda:0')
    parser.add_argument('--limit',type=int)
    parser.add_argument('--retry-interrupted',action='store_true')
    parser.add_argument('--config',type=Path,help='Frozen authoritative caption generation RunConfig')
    parser.add_argument('--judge-config',type=Path,help='Exact text judge configuration bound to final go receipt')
    parser.add_argument('--go-receipt',type=Path)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    config=RunConfig.model_validate_json(args.config.read_text()) if args.config else caption_config(args.protocol,root,args.device)
    if config.model_id!=AUDIO_MODEL or config.model_revision!=AUDIO_REVISION or config.prompt!=(args.protocol/'caption_prompt.txt').read_text():
        raise ValueError('caption generation configuration must use pinned model and frozen independent prompt')
    from musa.judging.configuration import validate_runtime_config
    validate_runtime_config(config,args.protocol,device=args.device,caption_generation=True)
    runtime=QwenRuntime(AUDIO_MODEL,AUDIO_REVISION,args.device)
    cache=CaptionCache(args.output/'caption-cache',runtime)
    pool=json.loads(args.pool.read_text())
    if args.split=='final':
        if not args.go_receipt or not args.judge_config:
            raise ValueError('final caption generation requires exact judge config and pilot go receipt')
        from musa.judging.study import captioner_signature,validate_go_receipt
        signature=captioner_signature({'generation_model_id':config.model_id,'generation_model_revision':config.model_revision,'generation_prompt_sha256':config.prompt_sha256,'preprocessing':config.preprocessing,'decoding':config.decoding,'environment':config.environment,'seed':config.seed})
        validate_go_receipt(json.loads(args.go_receipt.read_text()),RunConfig.model_validate_json(args.judge_config.read_text()),pool,signature)
    entries=pool['candidates'] if isinstance(pool,dict) else pool
    selected=[e for e in entries if e['split']==args.split]
    unique={e['audio_sha256']:e for e in selected}
    if args.limit is not None:
        unique=dict(list(sorted(unique.items()))[:args.limit])
    output={}
    mapping=args.output/'captions.json'
    if mapping.exists():
        output=json.loads(mapping.read_text())
    for source_hash,entry in unique.items():
        source=(args.audio_root/entry['audio_ref']).resolve()
        if not source.is_relative_to(args.audio_root.resolve()):
            raise ValueError('pool audio path escapes root')
        asset=prepare_audio(entry['candidate_id'],source,source_hash,args.output/'processed')
        try:
            caption,provenance,usage=cache.generate(asset,config,retry_interrupted=args.retry_interrupted)
            output[source_hash]={'caption':caption,'provenance':provenance.model_dump(mode='json'),'usage':usage}
        except Exception as exc:
            output[source_hash]=failed_caption_record(asset,config,cache,exc)
        atomic_json(mapping,output)
    # Silence is fixed protocol input, independent of all retrieval/pilot outcomes.
    import numpy as np
    import soundfile as sf
    silence=args.output/'silence.wav'
    silence.parent.mkdir(parents=True,exist_ok=True)
    sf.write(silence,np.zeros(32000,dtype='int16'),16000,subtype='PCM_16')
    silence_hash=hashlib.sha256(silence.read_bytes()).hexdigest()
    asset=prepare_audio('silence',silence,silence_hash,args.output/'processed')
    try:
        caption,provenance,usage=cache.generate(asset,config,retry_interrupted=args.retry_interrupted)
        output[silence_hash]={'caption':caption,'provenance':provenance.model_dump(mode='json'),'usage':usage,'control':'silence'}
    except Exception as exc:
        output[silence_hash]={**failed_caption_record(asset,config,cache,exc),'control':'silence'}
    atomic_json(mapping,output)
    print(json.dumps({'split':args.split,'caption_count':len(output),'mapping':str(mapping)}))


if __name__=='__main__':
    main()
