"""Build and verify a local portable expanded release; never performs inference."""
import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import mean, pstdev
import shutil
import tempfile

from musa.generated.artifacts import load_bundle
from musa.generated.runner import verify_pcm
from musa.retrieval.contracts import file_hash
from scripts.report_prompt_coherence import assess, summarize, write_json, outside
from scripts.audit_generated_collection import audit

ROOT = Path(__file__).resolve().parents[1]


def snapshot(root):
    return {str(p.relative_to(root)): file_hash(p) for p in sorted(root.rglob('*')) if p.is_file()}


def combined(package):
    rows = []
    for source in ('original', 'expansion'):
        bundle = package/'bundles'/source
        evidence = json.loads((package/'evidence'/f'{source}-timbre.json').read_bytes())
        report = assess(bundle, evidence)
        manifest, records = load_bundle(bundle/'manifest.json')
        for row in report['attempts']:
            request = records[row['request_id']]
            row.update(source_collection=manifest.collection_id, source_bundle=source,
                       prompt_template=request.prompt_template,
                       audio_path=(f"bundles/{source}/"+records[row['audio_id']].file.path) if row['audio_id'] else None)
            rows.append(row)
    slots = {}
    for row in rows:
        key = (row['labels']['role'], row['labels']['bpm'], row['labels']['timbre'], row['prompt_template'], row['seed'])
        if key in slots:
            raise ValueError('duplicate combined musical/template/seed identity')
        slots[key] = row
    if len(rows) != 192 or Counter(r['source_bundle'] for r in rows) != {'original':48,'expansion':144}:
        raise ValueError('expected exactly 48 preserved and 144 expansion attempts')
    conditions = sorted({k[:3] for k in slots})
    if len(conditions) != 24 or any((*c,t,s) not in slots for c in conditions for t in ('A','B') for s in (42,43,44,45)):
        raise ValueError('incomplete factorial matrix')
    def metrics(row):
        result = {}
        for field in ('duration','bpm','role','timbre'):
            c = row['coherence'][field]
            if c['status'] != 'available':
                result[field] = dict(status=c['status'], value=None)
                continue
            if field in ('bpm','role'): c = c['comparisons'][0]
            result[field] = dict(status='available', value=c['direct']['absolute'] if field=='bpm' else c['absolute'] if field=='duration' else c['margin'], rank=c.get('rank'))
        return result
    pairs=[]
    for condition in conditions:
        for seed in (42,43,44,45):
            a,b=(slots[(*condition,t,seed)] for t in ('A','B'))
            ma,mb=metrics(a),metrics(b)
            pairs.append(dict(condition=condition,seed=seed,A=a['sample_id'],B=b['sample_id'],metrics={f:dict(A=ma[f],B=mb[f],B_minus_A=mb[f]['value']-ma[f]['value'] if ma[f]['value'] is not None and mb[f]['value'] is not None else None, rank_B_minus_A=mb[f].get('rank')-ma[f].get('rank') if mb[f].get('rank') is not None and ma[f].get('rank') is not None else None) for f in ma}))
    def paired_summary(members):
        result={}
        for field in ('duration','bpm','role','timbre'):
            values=[p['metrics'][field]['B_minus_A'] for p in members if p['metrics'][field]['B_minus_A'] is not None]
            ranks=[p['metrics'][field]['rank_B_minus_A'] for p in members if p['metrics'][field]['rank_B_minus_A'] is not None]
            result[field]=dict(pairs=len(members),available=len(values),missing=len(members)-len(values),
                mean=mean(values) if values else None,minimum=min(values) if values else None,
                maximum=max(values) if values else None,exact_equal=sum(v==0 for v in values),
                mean_rank_difference=mean(ranks) if ranks else None)
        return result
    matched_summary=dict(overall=paired_summary(pairs),groups={
        field:{str(v):paired_summary([p for p in pairs if p['condition'][index]==v])
               for v in sorted({p['condition'][index] for p in pairs})}
        for index,field in enumerate(('role','bpm','timbre'))})
    variation=[]
    for condition in conditions:
        for template in ('A','B'):
            members=[slots[(*condition,template,s)] for s in (42,43,44,45)]
            spread={}
            for field in ('duration','bpm','role','timbre'):
                values=[metrics(r)[field]['value'] for r in members if metrics(r)[field]['value'] is not None]
                spread[field]=dict(available=len(values),missing=4-len(values),range=max(values)-min(values) if values else None,
                    population_stddev=pstdev(values) if values else None)
            variation.append(dict(spread=spread,condition=condition,prompt_template=template,seeds=[dict(seed=r['seed'],sample_id=r['sample_id'],metrics=metrics(r)) for r in members],summary=summarize(members)))
    groups={}
    for field in ('role','bpm','timbre','prompt_template','seed'):
        value=lambda r: r['labels'][field] if field in ('role','bpm','timbre') else r[field]
        groups[field]={str(v):dict(states=dict(Counter(r['attempt_state'] for r in rows if value(r)==v)),**summarize([r for r in rows if value(r)==v])) for v in sorted({value(r) for r in rows})}
    return dict(schema_version='musa-expanded-release-1',attempts=rows,summary=summarize(rows),states=dict(Counter(r['attempt_state'] for r in rows)),groups=groups,matched_templates=pairs,matched_template_summary=matched_summary,seed_variation=variation,independent_accuracy='not_assessed',quality_thresholds=None)


def verify(package):
    package=Path(package)
    expected=json.loads((package/'checksums.json').read_bytes())
    actual=snapshot(package); actual.pop('checksums.json',None)
    if expected != actual: raise ValueError('release checksum inventory mismatch')
    for name in ('original','expansion'):
        _,records=load_bundle(package/'bundles'/name/'manifest.json')
        verify_pcm(package/'bundles'/name,records)
        bundle=package/'bundles'/name
        technical=audit(bundle)
        coherence=assess(bundle,json.loads((package/'evidence'/f'{name}-timbre.json').read_bytes()))
        for kind,value in (('technical',technical),('coherence',coherence)):
            if value != json.loads((package/'evidence'/f'{name}-{kind}.json').read_bytes()):
                raise ValueError(f'{name} {kind} replay mismatch')
    replay=combined(package)
    encoded=json.dumps(replay,indent=2,sort_keys=True,allow_nan=False)+'\n'
    if encoded != (package/'report.json').read_text(): raise ValueError('report replay mismatch')
    return dict(verified=True,attempts=len(replay['attempts']),states=replay['states'],files=len(expected),bytes=sum((package/p).stat().st_size for p in expected),inference_free_replay=True)


def build(original, expansion, original_timbre, expansion_timbre, destination, *, execution_evidence=None):
    sources=[Path(p).resolve() for p in (original,expansion,original_timbre,expansion_timbre)]
    if execution_evidence is not None:
        sources.append(Path(execution_evidence).resolve())
    destination=Path(destination).resolve()
    for source in sources: outside(source,destination)
    if destination.exists(): raise FileExistsError('release destination exists')
    before={str(p):snapshot(p) if p.is_dir() else file_hash(p) for p in sources}
    destination.mkdir(parents=True)
    for name,source,evidence in zip(('original','expansion'),sources[:2],sources[2:4]):
        manifest,records=load_bundle(source/'manifest.json')
        # Copy only hash-bound bundle dependencies, excluding logs/listening/cache artifacts.
        refs={manifest.plan.path,manifest.protocol.path,*[r.path for r in manifest.records.values()]}
        for record in records.values():
            if record.kind=='descriptors' and record.producer_reference.startswith('objects/'):
                refs.add(record.producer_reference)
            for ref in (getattr(record,'file',None),getattr(record,'policy',None),getattr(record,'resource_addendum',None),getattr(record,'output',None),record.generator.environment if record.kind=='attempt' and record.generator else None):
                if ref: refs.add(ref.path)
        for relative in sorted(refs|{'manifest.json'}):
            if not (source/relative).resolve().is_relative_to(source):
                raise ValueError('bundle dependency escapes source')
            target=destination/'bundles'/name/relative
            target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source/relative,target)
        target=destination/'evidence'/f'{name}-timbre.json'; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(evidence,target)
    if execution_evidence is not None:
        shutil.copyfile(execution_evidence,destination/'evidence'/'execution.json')
    shutil.copytree(ROOT/'benchmarks/generated-v1',destination/'frozen'/'original')
    shutil.copytree(ROOT/'benchmarks/generated-expansion-v1',destination/'frozen'/'expansion')
    for name in ('original','expansion'):
        bundle=destination/'bundles'/name
        write_json(destination/'evidence'/f'{name}-technical.json',audit(bundle))
        write_json(destination/'evidence'/f'{name}-coherence.json',assess(bundle,json.loads((destination/'evidence'/f'{name}-timbre.json').read_bytes())))
    provenance = {}
    for directory in ('src/musa/generated','requirements'):
        for path in sorted((ROOT/directory).rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts:
                provenance[str(path.relative_to(ROOT))] = file_hash(path)
    for path in ('scripts/release_generated.py','scripts/record_expansion_execution.py','scripts/verify_prompt_coherence.py','scripts/generate_audio.py','scripts/analyze_generated.py','scripts/report_prompt_coherence.py','scripts/audit_generated_collection.py','src/musa/retrieval/clap.py'):
        provenance[path]=file_hash(ROOT/path)
    write_json(destination/'implementation-checksums.json',provenance)
    report=combined(destination)
    write_json(destination/'report.json',report)
    lines=['# Expanded generated audio release v1','','Descriptive evidence only; no quality thresholds or independent accuracy.','',
           '| Group | Attempts | Usable | Duration | BPM | Role | Timbre |',
           '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for field, groups in report['groups'].items():
        for value, group in groups.items():
            counts=[group['coverage'][f].get('available',0) for f in ('duration','bpm','role','timbre')]
            lines.append(f"| {field}={value} | {group['attempts']} | {group['states'].get('usable',0)} | "+' | '.join(map(str,counts))+' |')
    lines+=['', '96 matched template pairs and 48 four-seed groups are retained in report.json.',
            'Missing/conflicting histories remain explicit. Key is not_requested. Prompt labels are in prompt-labels.json.', '']
    (destination/'report.md').write_text('\n'.join(lines))
    write_json(destination/'prompt-labels.json',[{k:r[k] for k in ('sample_id','source_collection','attempt_id','prompt_template','seed','audio_path','audio_sha256','labels')} for r in report['attempts']])
    (destination/'README.md').write_text('Local expanded audio release. No independent accuracy or calibrated quality thresholds.\n\nVerify/replay from the recorded MUSA revision with:\n`uv run python -m scripts.release_generated verify /path/to/package`\n\nOriginal FLOAT WAV bytes preserved. Request labels are prompt-derived; evidence and unresolved label histories remain in source bundles. No audio upload or public redistribution authorized.\n\nGenerator terms: https://huggingface.co/stabilityai/stable-audio-3-medium (LICENSE.md and LICENSE_GEMMA.md). CLAP: https://github.com/LAION-AI/CLAP\n')
    if before != {str(p):snapshot(p) if p.is_dir() else file_hash(p) for p in sources}: raise ValueError('source changed')
    write_json(destination/'checksums.json',snapshot(destination))
    receipt=verify(destination)
    with tempfile.TemporaryDirectory() as temporary:
        relocated=Path(temporary)/'relocated'; shutil.copytree(destination,relocated)
        if verify(relocated)!=receipt: raise ValueError('relocation disagreement')
    return dict(**receipt,source_unchanged=True,relocation_verified=True,release_checksums_sha256=file_hash(destination/'checksums.json'))


def main():
    parser=argparse.ArgumentParser(description=__doc__); sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('build')
    for name in ('original','expansion','original-timbre','expansion-timbre','destination','receipt'): p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--execution-evidence',type=Path)
    p=sub.add_parser('verify');p.add_argument('package',type=Path)
    args=parser.parse_args()
    if args.command=='verify': print(json.dumps(verify(args.package),sort_keys=True))
    else:
        for source in (args.original,args.expansion,args.original_timbre,args.expansion_timbre,args.destination):
            outside(source,args.receipt)
        if args.execution_evidence is not None:
            outside(args.execution_evidence,args.receipt)
        args.receipt.parent.mkdir(parents=True,exist_ok=True)
        receipt=build(args.original,args.expansion,args.original_timbre,args.expansion_timbre,args.destination,execution_evidence=args.execution_evidence)
        write_json(args.receipt,receipt);print(json.dumps(receipt,sort_keys=True))

if __name__=='__main__':main()
