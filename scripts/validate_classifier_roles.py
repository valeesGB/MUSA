#!/usr/bin/env python3
"""Frozen FSLD annotation-based validation of the raw Essentia role sums.

Prepare with the regular uv environment; infer/summarize with .venv-screening.
No original classifier, catalog or experiment artifact is modified.
"""
import argparse
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import subprocess
import time
import zipfile

import numpy as np

from musa.screening import aggregate_role_scores, load_role_mapping, role_mapping_hash
try:
    from .validate_instrument_presence import measure, setup_model
    from .validate_precision_screen import write
except ImportError:
    from validate_instrument_presence import measure, setup_model
    from validate_precision_screen import write

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'benchmarks/classifier-role-validation-v1'
AUDIT=ROOT/'data/processed/fsld_audit'
SOURCE_MAP=ROOT/'src/musa/screening/essentia_roles_v1.json'


def read(path):
    return json.loads(path.read_text())


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda:f.read(1024*1024),b''):h.update(data)
    return h.hexdigest()


def preserve():
    for line in (OUT/'previous.sha256').read_text().splitlines():
        expected,name=line.split(maxsplit=1)
        if sha(ROOT/name.strip())!=expected:raise ValueError('previous evidence changed')


def check_split(refs):
    for key in ['id','group','sha256']:
        a,b=({r[key] for r in refs[s]} for s in ['development','heldout'])
        if a&b:raise ValueError('cross-split '+key+' overlap')
    for rows in refs.values():
        if len({r['id'] for r in rows})!=len(rows) or len({r['sha256'] for r in rows})!=len(rows):
            raise ValueError('duplicate reference')


def prepare(protocol):
    import pandas as pd
    import soundfile as sf
    if (OUT/'development.json').exists():raise FileExistsError('references already frozen')
    e=pd.read_parquet(AUDIT/'field_eligibility.parquet')
    e=e[(e.catalog=='full')&(e.field=='role')&e.eligible]
    x=pd.read_parquet(AUDIT/'identity_crosswalk.parquet');x=x[x.catalog=='full']
    c=pd.read_parquet(AUDIT/'fsld_full_catalog.corrected.parquet');c['row']=range(len(c))
    provenance=pd.read_parquet(AUDIT/'field_provenance.parquet')
    provenance=provenance[(provenance.catalog=='full')&(provenance.field=='role')]
    meta=read(ROOT/'data/raw/fsld/metadata.json')
    raw=pd.read_parquet(AUDIT/'raw_annotations.parquet');raw=raw[raw.catalog=='full']
    source_files=[AUDIT/f for f in ['field_eligibility.parquet','identity_crosswalk.parquet',
        'field_provenance.parquet','raw_annotations.parquet','fsld_full_catalog.corrected.parquet']]
    source_files += [ROOT/'data/raw/fsld/metadata.json',ROOT/'data/raw/fsld/annotations.zip']
    # Components join all available full-catalog uploader and duplicate-byte links.
    parent={}
    def find(a):
        parent.setdefault(a,a)
        if parent[a]!=a:parent[a]=find(parent[a])
        return parent[a]
    def union(a,b):
        a,b=find(a),find(b)
        parent[max(a,b)]=min(a,b)
    by_hash={}
    for row in x.to_dict('records'):
        uploader=meta[str(row['source_sound_id'])].get('username','')
        if not uploader:continue
        find(uploader)
        if row['sha256'] in by_hash:union(uploader,by_hash[row['sha256']])
        else:by_hash[row['sha256']]=uploader
    joined=e.merge(x,on=['catalog','row','sample_id','source_sound_id'],validate='one_to_one')
    joined=joined.merge(c[['row','role']],on='row',validate='one_to_one')
    origins=dict(zip(provenance.source_sound_id,provenance.role_origin))
    seed=protocol['reference']['seed']
    candidates=[]
    for row in joined.to_dict('records'):
        if row['policy_version']!='fsld-conservative-1' or origins[row['source_sound_id']]!='annotation_mapping':
            raise ValueError('unexpected annotation provenance')
        u=meta[str(row['source_sound_id'])].get('username','')
        if not u:continue
        component=find(u)
        row['group']=hashlib.sha256(component.encode()).hexdigest()
        row['split']='development' if int(hashlib.sha256((seed+component).encode()).hexdigest(),16)%2==0 else 'heldout'
        candidates.append(row)
    by_bytes={}
    for row in candidates:by_bytes.setdefault(row['sha256'],[]).append(row)
    unique=[];conflicts=[]
    for digest,rows in by_bytes.items():
        if len({r['role'] for r in rows})>1:conflicts.append(digest)
        else:unique.append(min(rows,key=lambda r:r['source_sound_id']))
    selected=[]
    for split in ['development','heldout']:
        for role in protocol['roles']:
            seen={};n=0
            ordered=sorted((r for r in unique if r['split']==split and r['role']==role),
                key=lambda r:hashlib.sha256((seed+str(r['source_sound_id'])).encode()).hexdigest())
            for row in ordered:
                group=row['group']
                if seen.get(group,0)>=3:continue
                seen[group]=seen.get(group,0)+1
                selected.append(row);n+=1
                if n==50:break
    refs={s:[] for s in ['development','heldout']}
    role_flag={'bass':'bass','drums':'percussion','keys':'chords','lead':'melody'}
    flags=set(role_flag.values())|{'fx','vocal'}
    with zipfile.ZipFile(ROOT/'data/raw/fsld/annotations.zip') as archive:
        for row in selected:
            sid=row['source_sound_id'];annotations=[]
            records=raw[raw.source_sound_id==sid].to_dict('records')
            if len(records)!=row['annotation_count']:raise ValueError('annotation count mismatch')
            for annotation in records:
                content=archive.read(annotation['member_path'])
                if hashlib.sha256(content).hexdigest()!=annotation['sha256']:raise ValueError('annotation bytes changed')
                a=json.loads(content);inst=a['instrumentation']
                if not flags<=set(inst) or any(not isinstance(inst[k],bool) for k in flags):
                    raise ValueError('incomplete/nonboolean role flags')
                if {k for k in flags if inst[k]}!={role_flag[row['role']]}:
                    raise ValueError('annotation role disagrees')
                annotations.append(dict(member=annotation['member_path'],sha256=annotation['sha256'],instrumentation=inst))
            path=ROOT/row['file_path']
            if sha(path)!=row['sha256']:raise ValueError('reference bytes changed')
            info=sf.info(path)
            refs[row['split']].append(dict(id=f'fsld:{sid}',source_sound_id=sid,
                role=row['role'],labels={r:int(r==row['role']) for r in protocol['roles']},
                group=row['group'],sha256=row['sha256'],path=row['file_path'],
                duration=info.duration,sample_rate=info.samplerate,channels=info.channels,
                annotation_count=row['annotation_count'],annotations=annotations))
    check_split(refs)
    for s,rows in refs.items():write(OUT/f'{s}.json',rows)
    write(OUT/'mapping.json',load_role_mapping())
    write(OUT/'reference-provenance.json',dict(protocol_sha256=sha(OUT/'protocol.json'),
        source_files_sha256={str(p.relative_to(ROOT)):sha(p) for p in source_files},
        source_mapping_sha256=sha(SOURCE_MAP),adapter_sha256=sha(ROOT/'src/musa/screening/roles.py'),
        mapping_sha256=role_mapping_hash(read(OUT/'mapping.json')),eligible_full_rows=len(joined),
        conflicting_audio_groups=conflicts,coverage={s:{r:dict(clips=sum(x['role']==r for x in rows),
            groups=len({x['group'] for x in rows if x['role']==r})) for r in protocol['roles']} for s,rows in refs.items()},
        preparation_packages={p:importlib.metadata.version(p) for p in ['pandas','pyarrow','soundfile','numpy']}))


def inputs():
    preserve()
    protocol=read(OUT/'protocol.json');refs={s:read(OUT/f'{s}.json') for s in ['development','heldout']}
    check_split(refs)
    provenance=read(OUT/'reference-provenance.json')
    if (provenance['protocol_sha256']!=sha(OUT/'protocol.json') or provenance['source_mapping_sha256']!=sha(SOURCE_MAP) or
        provenance['adapter_sha256']!=sha(ROOT/'src/musa/screening/roles.py') or provenance['mapping_sha256']!=role_mapping_hash(read(OUT/'mapping.json'))):
        raise ValueError('frozen mapping/protocol/adapter changed')
    return protocol,refs


def frozen_git(paths):
    for p in paths:
        b=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT)
        if hashlib.sha256(b).hexdigest()!=sha(p):raise ValueError('commit frozen inputs before inference')


class RecoveringModel:
    """Discard native state after an exception; never retry/drop the failed clip."""
    def __init__(self,factory):
        self.factory=factory;self.failed=True;self.vocabulary=None;self.reinitializations=-1
        self._reset()

    def _reset(self):
        vocab,load,predict,context=self.factory()
        if self.vocabulary is not None and vocab!=self.vocabulary:
            raise ValueError('vocabulary changed during recovery')
        self.vocabulary=vocab;self.load=load;self.predict=predict;self.context=context
        self.failed=False;self.reinitializations+=1

    def __call__(self,path):
        if self.failed:self._reset()
        try:return self.predict(self.load(path))
        except Exception:
            self.failed=True
            raise


def infer(protocol,split):
    protocol,refs=inputs();path=OUT/f'{split}-predictions.json'
    if path.exists():raise FileExistsError('preserve inspected predictions')
    freeze=[OUT/n for n in ['protocol.json','mapping.json','development.json','heldout.json','reference-provenance.json']]
    if split=='heldout':
        frozen=read(OUT/'thresholds.json')
        if frozen['development_sha256']!=sha(OUT/'development-predictions.json'):raise ValueError('development changed')
        freeze += [OUT/'thresholds.json',OUT/'development-predictions.json']
    frozen_git(freeze)
    model=RecoveringModel(lambda:setup_model('essentia'));vocab=model.vocabulary;mapping=read(OUT/'mapping.json')
    artifact=dict(vocabulary=vocab,inputs_sha256={p.name:sha(p) for p in freeze},
        runner_sha256=sha(Path(__file__)),predictions=[])
    for row in refs[split]:
        started=time.perf_counter()
        try:
            audio=ROOT/row['path']
            if sha(audio)!=row['sha256']:raise ValueError('reference audio changed')
            scores=np.asarray(model(audio))
            aggregation=aggregate_role_scores(vocab,scores,mapping=mapping)
            result=dict(scores=scores.tolist(),error=None,musa_role_aggregation=aggregation)
        except Exception as exc:
            error=f'{type(exc).__name__}: {exc}'
            result=dict(scores=None,error=error,musa_role_aggregation=aggregate_role_scores(vocab,None,mapping=mapping,error=error))
        artifact['predictions'].append(dict(id=row['id'],seconds=time.perf_counter()-started,reinitializations_so_far=model.reinitializations,**result))
        write(path,artifact)
    if split=='development':fit(protocol)


def checked(split,refs,protocol):
    a=read(OUT/f'{split}-predictions.json')
    for name,digest in a['inputs_sha256'].items():
        if sha(OUT/name)!=digest:raise ValueError('prediction input changed')
    ps={p['id']:p for p in a['predictions']}
    if len(ps)!=len(a['predictions']) or set(ps)!={r['id'] for r in refs}:raise ValueError('incomplete/duplicate predictions')
    config=read(OUT/'mapping.json');result={}
    for identity,p in ps.items():
        expected=aggregate_role_scores(a['vocabulary'],p['scores'],mapping=config,error=p['error'])
        if expected!=p['musa_role_aggregation']:raise ValueError('aggregation replay mismatch')
        result[identity]=dict(error=p['error'],scores=None if p['error'] else [expected['role_scores'][r] for r in protocol['roles']])
    return result


def fit_threshold(rows,ps,role,index,maximum):
    if set(r['labels'][role] for r in rows)!={0,1}:return None
    candidates={0.,math.nextafter(float(maximum),math.inf)}
    candidates.update(p['scores'][index] for p in ps.values() if p['scores'] is not None)
    return max(candidates,key=lambda t:(measure(rows,ps,role,index,t)['f1'],t))


def fit(protocol):
    protocol,refs=inputs();ps=checked('development',refs['development'],protocol)
    config=read(OUT/'mapping.json')
    thresholds={r:fit_threshold(refs['development'],ps,r,i,len(config['roles'][r])) for i,r in enumerate(protocol['roles'])}
    write(OUT/'thresholds.json',dict(thresholds=thresholds,development_sha256=sha(OUT/'development-predictions.json'),
        manifests_sha256={s:sha(OUT/f'{s}.json') for s in refs},protocol_sha256=sha(OUT/'protocol.json')))


def cluster_intervals(rows,ps,role,index,threshold,draws=10000,seed=20261108):
    groups=sorted({r['group'] for r in rows});indices={g:i for i,g in enumerate(groups)}
    counts=np.zeros((len(groups),3),dtype=np.int64)
    for r in rows:
        y=r['labels'][role];p=ps[r['id']]
        hit=p['scores'] is not None and threshold is not None and p['scores'][index]>=threshold
        counts[indices[r['group']]] += [bool(hit and y),bool(hit and not y),bool(not hit and y)]
    weights=np.random.default_rng(seed).multinomial(len(groups),np.full(len(groups),1/len(groups)),size=draws)
    tp,fp,fn=(weights@counts).T
    precision=np.divide(tp,tp+fp,out=np.zeros(draws),where=tp+fp>0)
    recall=np.divide(tp,tp+fn,out=np.zeros(draws),where=tp+fn>0)
    return dict(method='component cluster bootstrap; approximate coverage',groups=len(groups),draws=draws,
        precision_ci95=np.quantile(precision,[.025,.975]).tolist(),recall_ci95=np.quantile(recall,[.025,.975]).tolist(),
        precision_lower_adjusted=float(np.quantile(precision,.05/8)),recall_lower_adjusted=float(np.quantile(recall,.05/8)),
        undefined_precision_draws=int(np.sum(tp+fp==0)),undefined_recall_draws=int(np.sum(tp+fn==0)))


def argmax_diagnostic(rows,ps,roles):
    matrix={r:dict.fromkeys(roles+['failure'],0) for r in roles}
    for row in rows:
        p=ps[row['id']]
        winner='failure' if p['scores'] is None else roles[int(np.argmax(p['scores']))]
        matrix[row['role']][winner]+=1
    f1=[]
    for r in roles:
        tp=matrix[r][r];fp=sum(matrix[k][r] for k in roles if k!=r);fn=sum(matrix[r].values())-tp
        f1.append(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.)
    return dict(confusion=matrix,accuracy=sum(matrix[r][r] for r in roles)/len(rows),macro_f1=sum(f1)/len(f1),production_rule=False)


def summarize(protocol):
    protocol,refs=inputs();frozen=read(OUT/'thresholds.json');thresholds=frozen['thresholds']
    if frozen['development_sha256']!=sha(OUT/'development-predictions.json') or frozen['protocol_sha256']!=sha(OUT/'protocol.json') or frozen['manifests_sha256']!={s:sha(OUT/f'{s}.json') for s in refs}:raise ValueError('threshold provenance changed')
    predictions={s:checked(s,rows,protocol) for s,rows in refs.items()}
    config=read(OUT/'mapping.json');classes={};accept=protocol['acceptance']
    for index,role in enumerate(protocol['roles']):
        t=thresholds[role]
        if t!=fit_threshold(refs['development'],predictions['development'],role,index,len(config['roles'][role])):raise ValueError('threshold replay changed')
        metrics={s:measure(rows,predictions[s],role,index,t) for s,rows in refs.items()}
        support={s:dict(positive_groups=len({r['group'] for r in rows if r['role']==role}),negative_groups=len({r['group'] for r in rows if r['role']!=role}),single_annotator_positives=sum(r['role']==role and r['annotation_count']==1 for r in rows)) for s,rows in refs.items()}
        ci=cluster_intervals(refs['heldout'],predictions['heldout'],role,index,t)
        h=metrics['heldout']
        sufficient=all(metrics[s]['positives']>=accept['minimum_positive_clips_each_split'] and support[s]['positive_groups']>=accept['minimum_positive_groups_each_split'] and support[s]['negative_groups']>=accept['minimum_negative_groups_each_split'] for s in refs)
        checks=dict(support=sufficient,threshold=t is not None,no_failures=all(not m['failures'] for m in metrics.values()),
            prediction_support=h['predicted']>=accept['minimum_heldout_predictions'],precision=ci['precision_lower_adjusted']>=accept['precision_lower'],
            recall=ci['recall_lower_adjusted']>=accept['recall_lower'],ranking=h['average_precision'] is not None and h['average_precision']>=accept['average_precision'])
        eligible=all(checks.values())
        classes[role]=dict(threshold=t,splits=metrics,group_support=support,heldout_cluster_intervals=ci,checks=checks,
            disposition='annotated-reference criteria met' if eligible else 'insufficient evidence' if not sufficient else 'criterion not met',
            reference_eligible=eligible,generated_domain_eligible=False)
    result=dict(roles=classes,other_outputs=protocol['other_outputs'],
        argmax_diagnostic={s:argmax_diagnostic(rows,predictions[s],protocol['roles']) for s,rows in refs.items()},
        protocol_sha256=sha(OUT/'protocol.json'),thresholds_sha256=sha(OUT/'thresholds.json'),
        generated_audio_tested=False,heldout_now_inspected=True,
        inference={s:dict(attempts=len(rows),failures=sum(bool(p['error']) for p in read(OUT/f'{s}-predictions.json')['predictions'])) for s,rows in refs.items()})
    write(OUT/'summary.json',result);render(result)


def render(result):
    f=lambda x:'null' if x is None else f'{x:.3f}'
    lines=['# FSLD role-score validation','', 'Frozen mapping; development-only thresholds. Cluster intervals account for uploader groups.',
        'Annotation agreement on a selected reference subset; not calibrated probabilities or generated-domain validity.','',
        '| Role | Threshold | Dev positives | Heldout positives | Precision | Recall | Precision lower | Recall lower | AP | AUROC | Disposition |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for r,c in result['roles'].items():
        d,h=c['splits']['development'],c['splits']['heldout'];b=c['heldout_cluster_intervals']
        lines.append(f"| {r} | {f(c['threshold'])} | {d['positives']} | {h['positives']} | {f(h['precision'])} | {f(h['recall'])} | {f(b['precision_lower_adjusted'])} | {f(b['recall_lower_adjusted'])} | {f(h['average_precision'])} | {f(h['auroc'])} | {c['disposition']} |")
    lines += ['', 'Vocal: no positive support; fx/other: unsupported null scores.',
        'Lower bounds use cluster-bootstrap quantile 0.05/8; coverage is approximate, not exact.',
        'Raw-sum argmax is a separate diagnostic, never a production screening rule.','']
    for split,a in result['argmax_diagnostic'].items():
        lines.append(f"{split} raw argmax: accuracy {a['accuracy']:.3f}, macro F1 {a['macro_f1']:.3f}.")
    (OUT/'metrics.md').write_text('\n'.join(lines)+'\n')


def receipt(protocol):
    summarize(protocol)
    write(OUT/'run.json',dict(revision_before_final_report=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        packages={p:importlib.metadata.version(p) for p in ['essentia-tensorflow','numpy','soundfile']},
        code_sha256={p:sha(ROOT/p) for p in ['scripts/validate_classifier_roles.py','src/musa/screening/roles.py','scripts/validate_instrument_presence.py']},
        artifacts_sha256={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='run.json'},
        logs_sha256={s:sha(ROOT/f'data/processed/role-validation-{s}.log') for s in ['development','heldout']}))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('phase',choices=['prepare','infer','summarize','receipt']);p.add_argument('--split',choices=['development','heldout']);args=p.parse_args()
    preserve();protocol=read(OUT/'protocol.json')
    if args.phase=='infer':
        if not args.split:p.error('infer requires --split')
        infer(protocol,args.split)
    else:globals()[args.phase](protocol)


if __name__=='__main__':main()
