#!/usr/bin/env python3
"""Extract/resume a portable frozen CLAP bundle or verify transferred CPU queries."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.retrieval.clap import ClapEncoder
from musa.retrieval.contracts import adapt_audited_catalogs
from musa.retrieval.dense import extract_embeddings, verify_query_encoder

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    parser.add_argument('--audio-root',type=Path,default=Path('.'))
    parser.add_argument('--audit-root',type=Path,default=Path('data/processed/fsld_audit'))
    parser.add_argument('--catalog',choices=['proxy','full'],default='proxy')
    parser.add_argument('--device',default='cuda:0')
    parser.add_argument('--max-new',type=int)
    parser.add_argument('--verify-cpu',action='store_true')
    args=parser.parse_args()
    encoder=ClapEncoder(args.checkpoint,device='cpu' if args.verify_cpu else args.device)
    if args.verify_cpu:
        result=verify_query_encoder(args.output_dir,encoder)
    else:
        samples=[s for s in adapt_audited_catalogs(args.audit_root) if any(m.catalog==args.catalog for m in s.memberships)]
        revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        if subprocess.check_output(['git','status','--porcelain'],text=True).strip(): revision+='+working-tree'
        result=extract_embeddings(samples,args.output_dir,args.audio_root,encoder,catalog=args.catalog,
                                  max_new=args.max_new,code_version=revision)
    print(json.dumps(result))
