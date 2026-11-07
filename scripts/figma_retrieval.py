#!/usr/bin/env python3
"""Standalone FIGMA preparation, extraction and non-final retrieval."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.retrieval.figma import FigmaEncoder, extract, rank, artifact_identity, REVISIONS
from musa.retrieval.dense import load_embeddings, _json
from musa.retrieval.contracts import file_hash, resolve_path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['smoke','extract','retrieve'])
    p.add_argument('--root',type=Path,default=Path('output/figma-v1'))
    p.add_argument('--inventory',type=Path,default=Path('data/processed/full_library_run/imported/dense'))
    p.add_argument('--max-new',type=int)
    a=p.parse_args()
    samples,_,_,_=load_embeddings(a.inventory)
    if len(samples)!=9486:raise ValueError('full-library inventory changed')
    # Verify downloaded LFS hashes against pinned Hub metadata before loading weights.
    for path in (a.root/'models').rglob('*'):
        if not path.is_file() or '.cache' in path.parts:continue
        relative=path.relative_to(a.root/'models');name=relative.parts[0]
        meta=a.root/'models'/name/'.cache/huggingface/download'/Path(str(Path(*relative.parts[1:]))+'.metadata')
        if not meta.exists():raise ValueError('missing pinned download metadata: '+str(path))
        if meta.exists():
            lines=meta.read_text().splitlines(); expected=lines[1]
            if lines[0]!=REVISIONS[name]:raise ValueError('artifact revision mismatch')
            actual=file_hash(path) if len(expected)==64 else hashlib.sha1(b'blob '+str(path.stat().st_size).encode()+b'\0'+path.read_bytes()).hexdigest()
            if actual!=expected:raise ValueError('download integrity mismatch: '+str(path))
    identity=artifact_identity(a.root/'models')
    receipt=a.root/'model-files.json'
    if receipt.exists() and json.loads(receipt.read_text())!=identity:raise ValueError('model artifacts changed')
    _json(receipt,identity)
    encoder=FigmaEncoder(a.root)
    _json(a.root/'loading.json',dict(coverage=encoder.coverage,load_seconds=encoder.load_seconds))
    if a.command=='smoke':
        sample=samples[0];member=next(m for m in sample.memberships if m.catalog=='full')
        raw=resolve_path(Path('.'),member.audio_path).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=sample.audio_sha256:raise ValueError('source changed')
        start=time.monotonic();audio=encoder.audio(raw);text=encoder.text(['A warm bass loop.'])
        result=dict(sample_id=sample.sample_id,audio_sha256=sample.audio_sha256,audio=audio.tolist(),text=text.tolist(),seconds=time.monotonic()-start)
        import importlib
        import torch
        import numpy as np
        sys.path.insert(0,str((a.root/'source').resolve()))
        sys.dont_write_bytecode=True
        official=importlib.import_module('inference')
        checks=[]
        for sid in (sample.sample_id,'fsld:395035'):
            target=next(s for s in samples if s.sample_id==sid)
            member=next(m for m in target.memberships if m.catalog=='full')
            source=resolve_path(Path('.'),member.audio_path)
            with torch.inference_mode():expected=encoder.model.encode_audio(official.load_audio_batch([str(source)],10).to(encoder.device)).cpu().numpy()
            actual=encoder.audio(source.read_bytes())
            difference=float(np.max(np.abs(expected-actual)))
            if difference>1e-6:raise ValueError('official waveform/vector disagreement')
            checks.append(dict(sample_id=sid,maximum_absolute_difference=difference))
        result['official_preprocessing_checks']=checks
        _json(a.root/'smoke.json',result);print(json.dumps(dict(audio_shape=list(audio.shape),text_shape=list(text.shape),official_checks=checks)));return
    if a.command=='extract':
        result=extract(samples,a.root/'dense',Path('.'),encoder,a.max_new)
        print(json.dumps({k:v for k,v in result.items() if k!='sample_ids'}));return
    import numpy as np
    manifest=json.loads((a.root/'dense/manifest.json').read_text())
    if not manifest['complete'] or manifest['inventory_rows']!=len(samples) or manifest['sample_ids']!=[s.sample_id for s in samples]:raise ValueError('incomplete full-library extraction')
    if file_hash(a.root/'dense/audio.npy')!=manifest['matrix_sha256']:raise ValueError('matrix changed')
    if file_hash(a.root/'dense/resume.json')!=manifest['identity_sha256']:raise ValueError('inventory identity changed')
    resume=json.loads((a.root/'dense/resume.json').read_text())
    if resume['encoder']!=encoder.identity or resume['samples']!=[s.model_dump(mode='json') for s in samples]:raise ValueError('encoder/inventory changed')
    protocol=json.loads(Path('benchmarks/judges/simple-v2.1/protocol.json').read_text())
    allowed=protocol['benchmark']['query_splits']
    # Read only the non-final query inventory already frozen in the old benchmark plan.
    old=json.loads(Path('output/judges/default-v2.1/moss/plan.json').read_text())
    queries={e['query_id']:e['query_text'] for e in old['inventory']}
    if set(queries)!=set(allowed):raise ValueError('non-final query scope changed')
    matrix=np.load(a.root/'dense/audio.npy',allow_pickle=False)
    results=[];byid={s.sample_id:s for s in samples}
    for q,text in sorted(queries.items()):
        start=time.monotonic();v=encoder.text([text]);encoding=time.monotonic()-start
        start=time.monotonic();hits=rank(matrix,manifest['sample_ids'],v,5);ranking=time.monotonic()-start
        slots=[]
        for i,(sid,score) in enumerate(hits,1):
            s=byid[sid];m=next(m for m in s.memberships if m.catalog=='full')
            slots.append(dict(rank=i,sample_id=sid,audio_sha256=s.audio_sha256,audio_path=m.audio_path,score=score))
        results.append(dict(query_id=q,split=allowed[q],text=text,slots=slots,text_seconds=encoding,ranking_seconds=ranking))
    _json(a.root/'retrieval.json',dict(protocol_sha256=file_hash(Path('docs/evaluation/figma-retrieval-v1.md')),matrix_sha256=manifest['matrix_sha256'],queries=results))


if __name__=='__main__':main()
