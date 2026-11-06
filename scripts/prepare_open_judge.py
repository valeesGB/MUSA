#!/usr/bin/env python3
"""Download and hash-check pinned native open-model artifacts and reviewed source."""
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
    p.add_argument('--candidate',choices=['qwen3-omni','qwen3-omni-instruct','moss-music'],default='qwen3-omni')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    from huggingface_hub import HfApi,snapshot_download
    model,revision=MODEL_ID,MODEL_REVISION
    if a.candidate=='qwen3-omni-instruct':
        from musa.judging.omni import INSTRUCT_MODEL_ID as model,INSTRUCT_MODEL_REVISION as revision
    if a.candidate=='moss-music':
        from musa.judging.moss import MODEL_ID as model,MODEL_REVISION as revision,CODE_HASHES,SOURCE_REVISION
        import requests
        root=Path(__file__).resolve().parents[1]/'output/judges/open-audio-candidates/review/OpenMOSS--MOSS-Music--main'
        for name,expected in CODE_HASHES.items():
            response=requests.get(f'https://raw.githubusercontent.com/OpenMOSS/MOSS-Music/{SOURCE_REVISION}/{name}',timeout=30)
            response.raise_for_status()
            if hashlib.sha256(response.content).hexdigest()!=expected:raise ValueError('native code hash mismatch')
            target=root/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(response.content)
    info=HfApi().model_info(model,revision=revision,files_metadata=True)
    root=Path(snapshot_download(model,revision=revision,
        allow_patterns=['*.json','*.safetensors','*.txt','*.py','*.jinja','README.md'],max_workers=4))
    hashes={}
    for file in info.siblings:
        if not file.rfilename.endswith('.safetensors'):continue
        h=hashlib.sha256()
        with (root/file.rfilename).open('rb') as stream:
            for chunk in iter(lambda:stream.read(8*1024**2),b''):h.update(chunk)
        if file.lfs is None or h.hexdigest()!=file.lfs.sha256:
            raise ValueError('model shard hash mismatch')
        hashes[file.rfilename]=dict(sha256=h.hexdigest(),bytes=file.size)
    atomic_json(a.output,dict(model_id=model,revision=revision,
        license_declaration=info.card_data.to_dict(),weight_hashes=hashes))
    print(json.dumps(dict(revision=revision,shards=len(hashes),verified_bytes=sum(v['bytes'] for v in hashes.values()))))


if __name__=='__main__':main()
