#!/usr/bin/env python3
"""Download and hash-check only pinned Qwen3-Omni native model artifacts."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.judging.omni import MODEL_ID,MODEL_REVISION
from musa.judging.runner import atomic_json


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    from huggingface_hub import HfApi,snapshot_download
    info=HfApi().model_info(MODEL_ID,revision=MODEL_REVISION,files_metadata=True)
    root=Path(snapshot_download(MODEL_ID,revision=MODEL_REVISION,
        allow_patterns=['*.json','*.safetensors','*.txt','README.md'],max_workers=4))
    hashes={}
    for file in info.siblings:
        if not file.rfilename.endswith('.safetensors'):continue
        h=hashlib.sha256()
        with (root/file.rfilename).open('rb') as stream:
            for chunk in iter(lambda:stream.read(8*1024**2),b''):h.update(chunk)
        if file.lfs is None or h.hexdigest()!=file.lfs.sha256:
            raise ValueError('model shard hash mismatch')
        hashes[file.rfilename]=dict(sha256=h.hexdigest(),bytes=file.size)
    atomic_json(a.output,dict(model_id=MODEL_ID,revision=MODEL_REVISION,
        license_declaration=info.card_data.to_dict(),weight_hashes=hashes))
    print(json.dumps(dict(revision=MODEL_REVISION,shards=len(hashes),verified_bytes=sum(v['bytes'] for v in hashes.values()))))


if __name__=='__main__':main()
