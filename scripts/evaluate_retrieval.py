#!/usr/bin/env python3
"""Run frozen benchmark v1 identically on proxy or full portable artifacts."""
import argparse
from contextlib import contextmanager
import hashlib
from importlib.metadata import distributions
import json
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from musa.evaluation.benchmark import verify_freeze, latency_summary
from musa.evaluation.runner import execution, retrieve, aggregate, measurements
from musa.retrieval.contracts import Query, file_hash

@contextmanager
def deadline():
    def expired(*_):
        raise TimeoutError('120 second stage deadline')
    previous=signal.signal(signal.SIGALRM,expired); signal.alarm(120)
    try:
        yield
    finally:
        signal.alarm(0); signal.signal(signal.SIGALRM,previous)

def stage(fn):
    start=time.perf_counter_ns()
    with deadline():
        value=fn()
    return value,(time.perf_counter_ns()-start)/1e6

def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp'); temporary.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n'); temporary.replace(path)

def build(args,name,query):
    from musa.retrieval.engine import RetrievalEngine
    from musa.retrieval.clap import ClapEncoder
    from musa.retrieval.dense import verify_query_encoder
    kwargs=dict(catalog=args.catalog)
    if name not in ('A','C'):
        kwargs.update(descriptor_manifest=args.descriptor_manifest,descriptor_root=args.descriptor_root,descriptor_input_root=args.descriptor_input_root)
    encoder=ClapEncoder(args.checkpoint,device='cpu') if query is not None and query.text else None
    engine=RetrievalEngine(args.bundle,args.audio_root,encoder=encoder,**kwargs)
    if encoder:
        engine.verify_encoder()
    return engine

def worker(args, engines=None):
    row=json.loads((args.benchmark/'evaluation.json').read_text())['queries'][args.row]
    configs=json.loads((args.benchmark/'configurations.json').read_text())['configurations']
    original=Query.model_validate(row['query']); config=configs[args.configuration]
    _,query=execution(original,config,args.configuration)
    result=dict(query_id=row['id'],category=row['category'],configuration=args.configuration,
                original_query=original.model_dump(mode='json'), ids=[], timings=[], error=None)
    try:
        if engines is None:
            engine,loading=stage(lambda:build(args,args.configuration,query))
        else:
            engine=engines['catalog' if args.configuration in ('A','C') else 'all']; loading=None
        def run():
            vector,encoding=stage(lambda:engine.encode_query(query)) if query is not None and query.text else (None,None)
            outcome,retrieval=stage(lambda:retrieve(engine,original,config,args.configuration,vector))
            return outcome,dict(encoding_ms=encoding,retrieval_ms=retrieval)
        count=1 if args.mode=='cold' else 30
        for _ in range(0 if args.mode=='cold' else 5):
            run()
        for _ in range(count):
            outcome,timing=run()
            if result['timings'] and outcome['ids'] != result['ids']:
                raise ValueError('nondeterministic result IDs')
            result.update(outcome)
            timing['loading_ms']=loading if args.mode=='cold' else None
            timing['total_ms']=loading+(timing['encoding_ms'] or 0)+timing['retrieval_ms'] if args.mode=='cold' else (timing['encoding_ms'] or 0)+timing['retrieval_ms']
            result['timings'].append(timing)
    except Exception as exc:
        result.update(error=f'{type(exc).__name__}: {exc}',ids=[])
    dump(args.worker_output,result)

def warm_worker(args):
    from musa.retrieval.engine import RetrievalEngine
    full=build(args,'D',Query(text='encoder compatibility initialization'))
    catalog=RetrievalEngine(args.bundle,args.audio_root,catalog=args.catalog,encoder=full.encoder)
    catalog.verify_encoder()
    engines={'all':full,'catalog':catalog}
    rows=json.loads((args.benchmark/'evaluation.json').read_text())['queries']
    configurations=json.loads((args.benchmark/'configurations.json').read_text())['configurations']
    for name in configurations:
        for i,row in enumerate(rows):
            args.configuration=name; args.row=i; args.mode='warm'
            args.worker_output=args.warm_output/f'{name}-{row["id"]}-warm-0.json'
            worker(args,engines)


def main(args):
    for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
        if os.environ.get(key)!='1':
            raise ValueError(f'{key}=1 required before process start')
    freeze=verify_freeze(args.benchmark)
    from musa.retrieval.engine import RetrievalEngine
    from musa.retrieval.lexical import CONFIGURATION
    engine=RetrievalEngine(args.bundle,args.audio_root,catalog=args.catalog,descriptor_manifest=args.descriptor_manifest,
        descriptor_root=args.descriptor_root,descriptor_input_root=args.descriptor_input_root)
    from musa.retrieval.contracts import configuration_hash
    revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    dirty=subprocess.check_output(['git','diff','HEAD'],text=True)
    inputs={str(p):file_hash(p) for p in [args.bundle/'audio.manifest.json',args.bundle/'samples.manifest.json',args.bundle/'encoder.json',args.descriptor_manifest,args.checkpoint,args.audit_root/'field_eligibility.parquet']}
    settings=dict(benchmark=freeze,inputs=inputs,catalog=args.catalog,cold_repetitions=5,warmups=5,warm_repetitions=30,
                  timeout_seconds=120,threads=1,bm25=CONFIGURATION,bm25_sha256=configuration_hash(CONFIGURATION),
                  git_revision=revision,dirty_diff=dirty,python=sys.version,platform=platform.platform(),
                  cpu=Path('/proc/cpuinfo').read_text(),memory=Path('/proc/meminfo').read_text(),
                  packages=sorted(f'{d.metadata["Name"]}=={d.version}' for d in distributions()),
                  environment={k:os.environ.get(k) for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','CUDA_VISIBLE_DEVICES')},
                  os_file_cache='uncontrolled',device='cpu',worker_count=1)
    import torch
    from threadpoolctl import threadpool_info
    settings['torch_threads']=dict(intraop=torch.get_num_threads(),interop=torch.get_num_interop_threads())
    settings['blas_threadpools']=threadpool_info()
    settings['storage']=subprocess.check_output(['df','-T',str(args.bundle)],text=True)
    settings['devices']=subprocess.check_output(['nvidia-smi','--query-gpu=name,uuid,driver_version','--format=csv'],text=True)
    identity_path=args.output_dir/'run.json'
    if identity_path.exists():
        old=json.loads(identity_path.read_text())
        for key in ('benchmark','inputs','catalog','git_revision','dirty_diff'):
            if settings[key]!=old[key]:
                raise ValueError(f'incompatible resume: {key}')
    else:
        dump(identity_path,settings)
    rows=json.loads((args.benchmark/'evaluation.json').read_text())['queries']
    configurations=json.loads((args.benchmark/'configurations.json').read_text())['configurations']
    base=[sys.executable,str(Path(__file__).resolve()),'--bundle',str(args.bundle),'--audio-root',str(args.audio_root),
          '--descriptor-manifest',str(args.descriptor_manifest),'--descriptor-root',str(args.descriptor_root),
          '--descriptor-input-root',str(args.descriptor_input_root),'--checkpoint',str(args.checkpoint),
          '--catalog',args.catalog,'--benchmark',str(args.benchmark)]
    from musa.retrieval.filters import filter_candidates
    controls={}
    for row in rows:
        if row['category']=='impossible':
            controls[row['id']]=len(filter_candidates(Query.model_validate(row['query']),engine.dense_index.samples,catalog=args.catalog,descriptors=engine.descriptors).eligible)==0
    warm_marker=args.output_dir/'warm.complete'
    if not warm_marker.exists():
        log=args.output_dir/'warm.log'
        with log.open('w') as stream:
            process=subprocess.run(base+['--warm-output',str(args.output_dir/'raw')],stdout=stream,stderr=stream)
        if process.returncode:
            raise RuntimeError(f'warm process failed; see {log}')
        warm_marker.write_text('one loaded process completed all requests/configurations\n')
    outputs=[]
    for name in configurations:
        for i,row in enumerate(rows):
            for mode,repetitions in [('cold',5),('warm',1)]:
                for repetition in range(repetitions):
                    target=args.output_dir/'raw'/f'{name}-{row["id"]}-{mode}-{repetition}.json'
                    if not target.exists():
                        if mode=='warm':
                            raise RuntimeError(f'missing warm outcome {target}')
                        log=target.with_suffix('.log'); log.parent.mkdir(parents=True,exist_ok=True)
                        with log.open('w') as stream:
                            process=subprocess.run(base+['--worker-output',str(target),'--configuration',name,'--row',str(i),'--mode',mode],stdout=stream,stderr=stream)
                        if process.returncode or not target.exists():
                            raise RuntimeError(f'worker failed; see {log}')
                    outcome=json.loads(target.read_text()); outcome.update(mode=mode,repetition=repetition)
                    outputs.append(outcome)
            print(f'completed {name} {row["id"]}',flush=True)
    samples={s.sample_id:s for s in engine.dense_index.samples}; descriptors={d.sample_id:d for d in engine.descriptors}
    # One quality outcome per configuration/request; repeated timing outcomes are not extra queries.
    quality=[]
    for name in configurations:
        for row in rows:
            repeated=[o for o in outputs if o['configuration']==name and o['query_id']==row['id']]
            canonical=repeated[-1].copy()
            if any(o['error'] for o in repeated):
                canonical.update(error='one or more timing runs failed',ids=[])
            elif any(o['ids']!=canonical['ids'] for o in repeated):
                canonical.update(error='inconsistent repeat results',ids=[])
            quality.append(canonical)
    timing={}
    for name in configurations:
        timing[name]={}
        for mode in ('cold','warm'):
            matching=[o for o in outputs if o['configuration']==name and o['mode']==mode]
            timing[name][mode]={s:latency_summary([t[s] for o in matching if not o['error'] for t in o['timings'] if t[s] is not None]) for s in ('loading_ms','encoding_ms','retrieval_ms','total_ms')}
            timing[name][mode]['failed_workers']=sum(bool(o['error']) for o in matching)
    import pandas as pd
    eligibility=pd.read_parquet(args.audit_root/'field_eligibility.parquet')
    annotation_counts={(f'fsld:{r.source_sound_id}',r.field):int(r.annotation_count) for r in eligibility.itertuples() if r.catalog==args.catalog}
    for outcome in quality:
        outcome['metrics']={str(k):measurements(outcome,samples,descriptors,args.catalog,k,annotation_counts) for k in (1,3,5)}
    expected_empty={}
    for name in configurations:
        valid=[o for o in quality if o['configuration']==name and controls.get(o['query_id'])]
        successes=sum(not o['error'] and not o['ids'] for o in valid)
        expected_empty[name]=dict(validated_controls=len(valid),successful_empty=successes,accuracy=successes/len(valid) if valid else None)
    for name in timing:
        for mode in timing[name]:
            timing[name][mode]['per_query']={row['id']:{stage:latency_summary([t[stage] for o in outputs if o['configuration']==name and o['mode']==mode and o['query_id']==row['id'] and not o['error'] for t in o['timings'] if t[stage] is not None]) for stage in ('loading_ms','encoding_ms','retrieval_ms','total_ms')} for row in rows}
    summary=dict(metrics=aggregate(quality,samples,descriptors,args.catalog,annotation_counts),latency=timing,
                 impossible_controls=controls,expected_empty=expected_empty,
                 artifact_coverage=dict(library=len(samples),embeddings=len(engine.dense_index.manifest.sample_ids),
                 embedding_failures=len(engine.artifact_failures),indexable_fraction=len(engine.dense_index.manifest.sample_ids)/len(samples),descriptors=len(descriptors),descriptor_fraction=len(descriptors)/len(samples),
                 field_success_fractions={f:sum(getattr(d,f).value is not None for d in descriptors.values())/len(samples) for f in ('estimated_bpm','lfer','spectral_centroid_hz','rms_mean')},
                 descriptor_fields={f:sum(getattr(d,f).value is not None for d in descriptors.values()) for f in ('estimated_bpm','lfer','spectral_centroid_hz','rms_mean')}),
                 semantic_relevance=None,independent_musical_validity=None)
    dump(args.output_dir/'timings.json',[{key:o[key] for key in ('query_id','category','configuration','mode','repetition','error','timings')} for o in outputs])
    for outcome in quality:
        outcome.pop('timings',None)
    dump(args.output_dir/'outcomes.json',quality); dump(args.output_dir/'summary.json',summary)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('bundle','audio-root','descriptor-manifest','descriptor-root','descriptor-input-root','checkpoint'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--audit-root',type=Path,default=Path('data/processed/fsld_audit'))
    p.add_argument('--output-dir',type=Path)
    p.add_argument('--benchmark',type=Path,default=Path('benchmarks/v1'))
    p.add_argument('--catalog',choices=['proxy','full'],default='proxy')
    p.add_argument('--warm-output',type=Path)
    p.add_argument('--worker-output',type=Path)
    p.add_argument('--configuration'); p.add_argument('--row',type=int); p.add_argument('--mode',choices=['cold','warm'])
    args=p.parse_args()
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    if args.warm_output:
        warm_worker(args)
    elif args.worker_output:
        worker(args)
    else:
        if args.output_dir is None:p.error('--output-dir required')
        main(args)
