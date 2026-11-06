#!/usr/bin/env python3
"""Regenerate blinded top-five A/B/D pools without changing retrieval settings."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.evaluation.runner import retrieve
from musa.judging.pools import audit_suite, build_pools
from musa.retrieval.clap import ClapEncoder
from musa.retrieval.contracts import Query, file_hash
from musa.retrieval.engine import RetrievalEngine


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root',type=Path,required=True,help='Checkout holding frozen data and CLAP checkpoint')
    parser.add_argument('--protocol-dir',type=Path,default=Path('benchmarks/judges/v1'))
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--device',choices=['cpu','cuda'],default='cuda')
    args=parser.parse_args()
    root=args.source_root.resolve(); protocol_dir=args.protocol_dir.resolve()
    protocol=json.loads((protocol_dir/'protocol.json').read_text())
    freeze=json.loads((protocol_dir/'freeze.json').read_text())
    freeze_sha=file_hash(protocol_dir/'freeze.json')
    protocol_sha=file_hash(protocol_dir/'protocol.json')
    for name,sha in freeze['files'].items():
        if file_hash(protocol_dir/name)!=sha:
            raise ValueError(f'protocol freeze hash mismatch: {name}')
    here=Path(__file__).resolve().parents[1]
    queries=here/'benchmarks/v1/listening_queries.json'; config_path=here/'benchmarks/v1/configurations.json'
    if file_hash(queries)!=protocol['source_query_sha256'] or file_hash(config_path)!=protocol['source_configuration_sha256']:
        raise ValueError('frozen retrieval query/configuration mismatch')
    suite=json.loads(queries.read_text()); configs=json.loads(config_path.read_text())['configurations']
    audit_suite(suite,protocol)
    base=root/'data/processed/full_library_run/imported'
    bundle=base/'dense'
    encoder=ClapEncoder(root/'data/models/clap/music_audioset_epoch_15_esc_90.14.pt',device=args.device)
    engine=RetrievalEngine(bundle,root,catalog='full',descriptor_manifest=base/'acoustics/descriptors.manifest.json',
        descriptor_root=base/'acoustics',descriptor_input_root=base/'retrieval_contracts',encoder=encoder)
    engine.verify_encoder()
    outcomes={}
    for item in suite['queries']:
        qid=item['id']; query=Query.model_validate(item['query'])
        try:
            vector=engine.encode_query(query); vector_error=None
        except Exception as exc:
            vector=None; vector_error=type(exc).__name__
        for system in ('A','B','D'):
            try:
                if system!='B' and vector_error:
                    raise RuntimeError('query_encoding_failed:'+vector_error)
                if system=='A':
                    hits=engine.dense_index.search(vector,top_k=5)
                    outcome=dict(ids=[x.sample_id for x in hits],scores=[x.score for x in hits])
                else:
                    outcome=retrieve(engine,query,configs[system],system,vector=vector)
                outcomes[qid,system]=outcome
            except Exception as exc:
                outcomes[qid,system]=dict(ids=[],error=type(exc).__name__)
        print(qid,{s:len(outcomes[qid,s]['ids']) for s in ('A','B','D')},flush=True)
    if file_hash(protocol_dir/'freeze.json')!=freeze_sha or file_hash(protocol_dir/'protocol.json')!=protocol_sha:
        raise ValueError('protocol changed during pool generation; regenerate')
    inputs={}
    for path in [queries,config_path,*[protocol_dir/n for n in ('protocol.json','freeze.json','prompt.txt','caption_prompt.txt')],
                 *[bundle/n for n in ('audio.manifest.json','samples.manifest.json','encoder.json')],
                 base/'acoustics/descriptors.manifest.json']:
        # Role-qualified basename prevents duplicate manifest names from overwriting.
        key=str(path.relative_to(here)) if path.is_relative_to(here) else ('source/'+str(path.relative_to(root)) if path.is_relative_to(root) else 'protocol/'+path.name)
        inputs[key]=file_hash(path)
    implementation={str(p.relative_to(here)):file_hash(p) for p in
        [here/'scripts/prepare_judge_pools.py',here/'src/musa/judging/pools.py',
         *[here/'src/musa/retrieval'/n for n in ('clap.py','dense.py','engine.py','fusion.py','filters.py','lexical.py')],
         here/'src/musa/evaluation/runner.py',here/'src/musa/evaluation/benchmark.py']}
    provenance=dict(input_files=inputs,implementation=implementation,
                    protocol_sha256=file_hash(protocol_dir/'protocol.json'), frozen_retrieval=True)
    summary=build_pools(suite,protocol,outcomes,{s.sample_id:s for s in engine.dense_index.samples},root,args.output,provenance)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
