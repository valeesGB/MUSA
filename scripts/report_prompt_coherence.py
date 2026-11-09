#!/usr/bin/env python3
"""Export prompt labels and descriptive coherence, reusing collection validation."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
from statistics import mean

if __package__:
    from scripts.audit_generated_collection import audit
else:
    from audit_generated_collection import audit
from musa.generated.artifacts import load_bundle
from musa.retrieval.contracts import file_hash

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / 'benchmarks/generated-v1/prompt-coherence-policy-v1.json'
CONFIG = ROOT / 'benchmarks/generated-v1/timbre-scoring-v1.json'


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+'\n')


def outside(bundle, output):
    if output.resolve().is_relative_to(bundle.resolve()) or bundle.resolve().is_relative_to(output.resolve()):
        raise ValueError('output must be outside and separate from bundle')


def unavailable(reason):
    return dict(status='unavailable', reason=reason)


def deviation(observed, target):
    delta = observed - target
    return dict(observed=observed, target=target, signed=delta, absolute=abs(delta), relative=delta/target)


def competition(scores, requested):
    if requested not in scores or len(scores) < 2:
        raise ValueError('missing requested score or competitors')
    if any(type(v) not in (int, float) or not math.isfinite(v) or not -1 <= v <= 1 for v in scores.values()):
        raise ValueError('invalid cosine score')
    value = scores[requested]
    others = {k:v for k,v in scores.items() if k != requested}
    return dict(status='available', scores=scores, requested_score=value,
                rank=1+sum(v > value for v in others.values()),
                tied_alternatives=sorted(k for k,v in others.items() if v == value),
                margin=value-max(others.values()))


def evidence_status(comparisons, signature):
    available = [signature(c) for c in comparisons if c['status'] == 'available']
    if len({json.dumps(v, sort_keys=True) for v in available}) > 1:
        return 'conflicting'
    if available:
        return 'available_with_unavailable_history' if len(available) != len(comparisons) else 'available'
    return 'unavailable'


def score_timbres(bundle, encoder):
    """Bounded inference only. Constructor failure is handled by the CLI caller."""
    from musa.retrieval.clap import prepare_waveform, read_audio, unit_vectors
    manifest, records = load_bundle(bundle/'manifest.json')
    config = json.loads(CONFIG.read_bytes())
    descriptions = config['descriptions']
    texts = {role:unit_vectors(encoder.text(list(ds.values())), rows=2).astype('float64')
             for role,ds in descriptions.items()}
    rows = []
    for a in sorted((r for r in records.values() if r.kind == 'attempt'), key=lambda a:a.attempt_id):
        if not a.audio_id:
            continue
        audio, request = records[a.audio_id], records[a.request_id]
        row = dict(attempt_id=a.attempt_id, audio_id=audio.record_id,
                   sample_id=audio.sample_id, audio_sha256=audio.file.sha256)
        try:
            wave, rate, _ = read_audio(bundle/audio.file.path, audio.file.sha256)
            vector = unit_vectors(encoder.audio(prepare_waveform(wave, rate)), rows=1).astype('float64')
            values = (vector @ texts[request.requested_role].T)[0]
            row.update(status='available', scores=dict(zip(descriptions[request.requested_role], map(float, values))))
        except Exception as exc:
            row.update(unavailable(f'{type(exc).__name__}: {exc}'))
        rows.append(row)
    return dict(schema_version='musa-timbre-evidence-1', manifest_sha256=file_hash(bundle/'manifest.json'),
                configuration_sha256=file_hash(CONFIG), implementation_sha256=file_hash(Path(__file__)),
                encoder_implementation_sha256=file_hash(ROOT/'src/musa/retrieval/clap.py'),
                runtime=encoder.metadata(), attempts=rows)


def summarize(rows):
    result = dict(attempts=len(rows), coverage={f:dict(Counter(r['coherence'][f]['status'] for r in rows))
                                               for f in ('duration','bpm','role','timbre')})
    for field, metric in [('duration','absolute'), ('bpm','absolute'), ('role','margin'), ('timbre','margin')]:
        values = []
        ranks = Counter()
        for r in rows:
            e = r['coherence'][field]
            if e['status'] != 'available':
                continue
            c = e if field in ('duration','timbre') else e['comparisons'][0]
            values.append(c['direct'][metric] if field == 'bpm' else c[metric])
            if field in ('role','timbre'):
                ranks[str(c['rank'])] += 1
        result[field] = dict(metric=metric, n=len(values), minimum=min(values) if values else None,
                             maximum=max(values) if values else None, mean=mean(values) if values else None)
        if ranks:
            result[field]['ranks'] = dict(ranks)
    return result


def assess(bundle, timbre=None):
    bundle = Path(bundle)
    technical = audit(bundle)  # Existing hash, PCM, frozen-plan and evidence-join checks.
    manifest, records = load_bundle(bundle/'manifest.json')
    if file_hash(bundle/'manifest.json') != technical['manifest_sha256']:
        raise ValueError('bundle changed during reporting')
    timbre_rows = {}
    if timbre is not None:
        if (timbre['schema_version'] != 'musa-timbre-evidence-1' or
            timbre['manifest_sha256'] != technical['manifest_sha256'] or
            timbre['configuration_sha256'] != file_hash(CONFIG)):
            raise ValueError('timbre input/configuration mismatch')
        for row in timbre['attempts']:
            if row['attempt_id'] in timbre_rows:
                raise ValueError('duplicate timbre attempt')
            timbre_rows[row['attempt_id']] = row
    output = []
    for row in technical['attempts']:
        a, request = row['attempt'], row['request']
        audio = row.get('audio')
        labels = dict(provenance='prompt-derived', prompt=request['prompt'],
            prompt_status='available' if request['prompt'] is not None else 'unavailable',
            role=request['requested_role'], bpm=request['requested_bpm'],
            timbre=request['requested_timbre'], duration_seconds=request['requested_duration_seconds'])
        entry = dict(attempt_id=a['attempt_id'], attempt_record_id=a['record_id'],
            request_id=request['record_id'], sample_id=f"synthetic:{manifest.collection_id}:{a['attempt_id']}",
            attempt_state=a['state'], family_id=a['family_id'], seed=request['seed'], labels=labels,
            audio_id=audio['record_id'] if audio else None, audio_sha256=audio['file']['sha256'] if audio else None,
            references=dict(attempt=row['attempt_reference'], request=row['request_reference']))
        coherence = dict(key=dict(status='not_requested'), optional_diagnostics='not_required')
        if not audio:
            coherence.update({f:unavailable('absent_audio:'+a['state']) for f in ('duration','bpm','role','timbre')})
        else:
            coherence['duration'] = dict(status='available', unit='seconds', **deviation(audio['duration_seconds'], labels['duration_seconds']))
            bpm = []
            for d in sorted(row['descriptors'], key=lambda d:d['record_id']):
                m = d['estimated_bpm']
                c = dict(record_id=d['record_id'], reference=d['reference'])
                if m is None or m['value'] is None:
                    c.update(unavailable(m['failure_reason'] if m else 'missing_estimate'))
                else:
                    c.update(status='available', unit='BPM', **{name:deviation(m['value'], labels['bpm']*factor)
                        for name,factor in [('direct',1),('half_requested',.5),('double_requested',2)]})
                bpm.append(c)
            coherence['bpm'] = dict(status=evidence_status(bpm, lambda c:c['direct']['observed']), comparisons=bpm)
            roles = []
            for p in sorted(row['predictions'], key=lambda p:p['record_id']):
                c = dict(record_id=p['record_id'], reference=p['reference'], classifier=p['role'])
                scores = p['role']['scores']
                if scores is None or set(scores) != {'bass','drums','keys','lead'}:
                    c.update(unavailable(p['role']['reason'] or 'incomplete_scores'))
                else:
                    c.update(competition(scores, labels['role']))
                roles.append(c)
            coherence['role'] = dict(status=evidence_status(roles, lambda c:c['scores']), comparisons=roles)
            t = timbre_rows.get(a['attempt_id'])
            if t is None:
                coherence['timbre'] = unavailable(timbre.get('limitation', 'missing_timbre_evidence') if timbre else 'timbre_scoring_not_run')
            else:
                if any(t[k] != entry[k] for k in ('audio_id','sample_id','audio_sha256')):
                    raise ValueError('timbre identity/hash mismatch')
                if t['status'] == 'available':
                    if set(t['scores']) != set(json.loads(CONFIG.read_bytes())['descriptions'][labels['role']]):
                        raise ValueError('timbre alternatives mismatch')
                    coherence['timbre'] = competition(t['scores'], labels['timbre'])
                elif t['status'] == 'unavailable' and t.get('reason'):
                    coherence['timbre'] = unavailable(t['reason'])
                else:
                    raise ValueError('invalid timbre evidence status')
        entry['coherence'] = coherence
        output.append(entry)
    if set(timbre_rows) - {r['attempt_id'] for r in output if r['audio_id']}:
        raise ValueError('unexpected timbre attempt')
    return dict(schema_version='musa-prompt-coherence-1', collection_id=manifest.collection_id,
        bindings=dict(manifest_sha256=technical['manifest_sha256'], plan=technical['plan'], protocol=technical['protocol'],
            freeze_sha256=file_hash(ROOT/'benchmarks/generated-v1/freeze.json'),
            technical_amendment_sha256=file_hash(ROOT/'benchmarks/generated-v1/automatic-assessment-amendment-v1.json'),
            technical_assessment_sha256=file_hash(ROOT/'docs/experiments/artifacts/generated-assessment-v1/assessment.json'),
            policy_sha256=file_hash(POLICY), timbre_configuration_sha256=file_hash(CONFIG),
            implementation_sha256=file_hash(Path(__file__)), auditor_sha256=file_hash(ROOT/'scripts/audit_generated_collection.py'),
            bundle_validator_sha256=file_hash(ROOT/'src/musa/generated/artifacts.py'),
            encoder_implementation_sha256=file_hash(ROOT/'src/musa/retrieval/clap.py'),
            timbre_evidence_sha256=None),
        integrity_verified=technical['integrity_verified'], byte_duplicate_groups=technical['byte_duplicate_groups'],
        summary=summarize(output), groups={field:{str(value):summarize([r for r in output if r['labels'][field] == value])
            for value in sorted({r['labels'][field] for r in output})} for field in ('role','bpm','timbre')},
        independent_accuracy='not_assessed', attempts=output)


def export(bundle, output, timbre_path=None):
    bundle, output = Path(bundle), Path(output)
    outside(bundle, output)
    timbre = json.loads(Path(timbre_path).read_bytes()) if timbre_path else None
    report = assess(bundle, timbre)
    if timbre_path:
        report['bindings']['timbre_evidence_sha256'] = file_hash(Path(timbre_path))
    output.mkdir(parents=True, exist_ok=True)
    write_json(output/'coherence.json', report)
    lines = ['# Prompt labels and descriptive audio coherence v1', '',
        'No thresholds or overall musical-quality pass. Independent accuracy is unassessed.', '',
        '| Group | Attempts | Duration available | BPM available | Role available | Timbre available |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for group, summary in [('all',report['summary'])]+[(f'{f}={v}',s) for f,g in report['groups'].items() for v,s in g.items()]:
        counts = [summary['coverage'][f].get('available',0) for f in ('duration','bpm','role','timbre')]
        lines.append(f"| {group} | {summary['attempts']} | "+' | '.join(map(str,counts))+' |')
    lines += ['', 'Numeric summaries (absolute deviations in seconds/BPM; cosine margins):', '',
              '```json', json.dumps(report['summary'],indent=2,sort_keys=True), '```', '',
              'All labels, deviations, half/double tempo comparisons, scores, ranks, ties, margins and evidence references are in coherence.json. Key is not_requested; acoustic diagnostics are optional. Classifier abstention is preserved.', '',
              f"JSON SHA-256: `{file_hash(output/'coherence.json')}`.", '']
    (output/'coherence.md').write_text('\n'.join(lines))
    write_json(output/'checksums.json', {p.name:file_hash(p) for p in (output/'coherence.json',output/'coherence.md')})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--timbre-evidence',type=Path)
    parser.add_argument('--score-timbres',action='store_true')
    parser.add_argument('--checkpoint',type=Path)
    args = parser.parse_args()
    outside(args.bundle,args.output)
    if args.score_timbres:
        from musa.retrieval.clap import ClapEncoder
        if args.checkpoint is None:
            parser.error('--checkpoint required with --score-timbres')
        try:
            encoder = ClapEncoder(args.checkpoint,device='cpu')
            evidence = score_timbres(args.bundle,encoder)
        except Exception as exc:
            evidence = dict(schema_version='musa-timbre-evidence-1',
                manifest_sha256=file_hash(args.bundle/'manifest.json'), configuration_sha256=file_hash(CONFIG),
                implementation_sha256=file_hash(Path(__file__)),
                limitation=f'{type(exc).__name__}: {exc}', attempts=[])
        args.output.parent.mkdir(parents=True,exist_ok=True)
        write_json(args.output,evidence)
    else:
        report = export(args.bundle,args.output,args.timbre_evidence)
        print(json.dumps(report['summary'],sort_keys=True))


if __name__ == '__main__':
    main()
