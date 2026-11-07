#!/usr/bin/env python3
"""Download pinned public FIGMA source and model artifacts; no inference."""
import argparse
import hashlib
from pathlib import Path
import sys
import urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.retrieval.figma import REVISIONS,SOURCE_REVISION

SOURCE_HASHES={
 'LICENSE':'f4930532e0816e12e098a491219b8efadbc6ff81fcfd6113c7ba3f0341ad38e5',
 'README.md':'af1a86a25c4831fbf296a1050efe3367f0e892f68f930105e1f21c514bc40a7a',
 'figma_model.py':'d268afdb4272276a54b3d6d4761ccd0dc66a8ccc2a88508a7e00d09abef518a7',
 'inference.py':'b93f7987443ee44635a8a1cd7024111f0c85b8dbf715d1d65aae6b08e06fafd5',
 'requirements.txt':'3ab1f1b2cfa08564149c48f5a30e411bd180b9660d7088bc7a74274b1777bf2d',
}


def main():
    from huggingface_hub import snapshot_download
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path('output/figma-v1'));a=p.parse_args()
    source=a.root/'source';source.mkdir(parents=True,exist_ok=True)
    for name,expected in SOURCE_HASHES.items():
        with urllib.request.urlopen(f'https://raw.githubusercontent.com/nishitanand/FIGMA/{SOURCE_REVISION}/{name}',timeout=60) as response:raw=response.read()
        if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('source integrity mismatch: '+name)
        path=source/name
        if path.exists() and path.read_bytes()!=raw:raise ValueError('existing source changed: '+name)
        if not path.exists():path.write_bytes(raw)
    repos={'figma':'nishitanand/FIGMA','muq':'OpenMuQ/MuQ-large-msd-iter','e5':'intfloat/multilingual-e5-large-instruct'}
    for name,repo in repos.items():
        snapshot_download(repo,revision=REVISIONS[name],local_dir=str(a.root/'models'/name),
            allow_patterns=['*.json','*.safetensors','*.ckpt','*.model','tokenizer*','*.txt'],max_workers=3)


if __name__=='__main__':main()
