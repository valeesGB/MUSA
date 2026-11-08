#!/usr/bin/env python3
"""TASK-027 v3: frozen precision-focused thresholds and fresh confirmation.

Run statistical and model phases with .venv-screening / requirements/screening.lock.
Never modifies v1/v2 evidence. Full protocol lives in the v3 artifact directory.
"""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import statistics
import subprocess
import tarfile
import time

try:
    from . import validate_instrument_presence as presence
    from .validate_instrument_classifiers import digest
except ImportError:
    import validate_instrument_presence as presence
    from validate_instrument_classifiers import digest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'benchmarks/classifier-feasibility-v3'
V2 = ROOT / 'benchmarks/classifier-feasibility-v2'
DATA = ROOT / 'data/raw/openmic-2018'
MODELS = ['essentia', 'panns']


def read(path):
    return json.loads(path.read_text())


def write(path, value):
    """Atomic compact artifact writes, without thousands of score-only diff lines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, allow_nan=False, sort_keys=False, separators=(',', ':')) + '\n')
    temp.replace(path)


def preserve():
    for line in (OUT / 'previous.sha256').read_text().splitlines():
        expected, path = line.split(maxsplit=1)
        if digest(ROOT / path.strip()) != expected:
            raise ValueError('prior evidence changed: ' + path)


def precision_fit(rows, predictions, target, index, rule):
    """Development-only constrained recall optimization; no feasible point => abstain."""
    candidates = {0., 1.}
    for row in rows:
        p = predictions[row['id']]
        if row['labels'].get(target) is not None and p['scores'] is not None:
            candidates.add(p['scores'][index])
    evaluated = []
    for threshold in sorted(candidates):
        m = presence.measure(rows, predictions, target, index, threshold)
        feasible = (m['predicted'] >= rule['minimum_predicted'] and
            m['precision'] is not None and m['precision'] >= rule['minimum_precision'] and
            m['precision_ci95'][0] >= rule['minimum_precision_wilson95_lower'])
        evaluated.append(dict(threshold=threshold, feasible=feasible, metrics=m))
    feasible = [c for c in evaluated if c['feasible']]
    best = max(feasible, key=lambda c: (c['metrics']['recall'], c['metrics']['precision'], c['threshold'])) if feasible else None
    return dict(threshold=best['threshold'] if best else None,
        disposition='fitted' if best else 'development abstention',
        candidates=evaluated)


def bounds(tp, fp, positives, negatives, alpha=.05 / 8):
    """Stratified prevalence-0.5 precision bound from exact binomial components."""
    from scipy.stats import beta
    if not positives or not negatives:
        return dict(tpr_lower=None, fpr_upper=None, standardized_precision_lower=None)
    tpr_lower = float(beta.ppf(alpha, tp, positives - tp + 1)) if tp else 0.
    fpr_upper = float(beta.ppf(1 - alpha, fp + 1, negatives - fp)) if fp < negatives else 1.
    return dict(tpr_lower=tpr_lower, fpr_upper=fpr_upper,
        standardized_precision_lower=tpr_lower / (tpr_lower + fpr_upper))


def planning(protocol):
    from scipy.stats import beta, binom
    import numpy as np
    alpha = .05 / 8
    rows = []
    for n in [30, 60, 100, 120]:
        ks = np.arange(n + 1)
        lower = np.array([0 if k == 0 else beta.ppf(alpha, k, n-k+1) for k in ks])
        upper = np.array([1 if k == n else beta.ppf(1-alpha, k+1, n-k) for k in ks])
        accept = ((lower[:, None] / (lower[:, None] + upper[None, :]) >= .8) &
                  (lower[:, None] >= .6) & (ks[:, None] + ks[None, :] >= 60))
        prob = (binom.pmf(ks, n, .8)[:, None] * binom.pmf(ks, n, .04)[None, :] * accept).sum()
        rows.append(dict(per_stratum=n, count_gate_probability=float(prob),
                         expected_predictions=n * (.8 + .04)))
    write(OUT / 'sample-plan.json', dict(protocol_sha256=digest(OUT/'protocol.json'),
        assumed_tpr=.8, assumed_fpr=.04, assumed_standardized_precision=.8/(.8+.04),
        endpoint_alpha=alpha, rows=rows,
        limitations='Illustrative model only; excludes AP, development threshold success, annotation errors, distribution shift and selection bias. Not measured classifier performance.'))


def check_freshness(rows):
    old = [r for s in ['development', 'heldout'] for r in read(V2/f'{s}.json')]
    for key in ['id', 'group', 'artist', 'sha256']:
        previous = {r[key] for r in old}
        values = [r[key] for r in rows]
        if previous & set(values):
            raise ValueError('previous reference overlap: ' + key)
        if len(values) != len(set(values)):
            raise ValueError('new reference duplicate: ' + key)
    v1_hashes = {r['sha256'] for s in ['development', 'heldout']
                 for r in read(ROOT/f'benchmarks/classifier-feasibility-v1/{s}.json')}
    if v1_hashes & {r['sha256'] for r in rows}:
        raise ValueError('v1 reference byte overlap')


def prepare(protocol):
    import soundfile as sf
    if (OUT/'heldout.json').exists():
        raise FileExistsError('references already frozen; use a new version')
    provenance = read(V2/'reference-provenance.json')
    for name in ['openmic-2018-metadata.csv', 'openmic-2018-aggregated-labels.csv', 'checksums']:
        if digest(DATA/name) != provenance['metadata_sha256'][name]:
            raise ValueError('source metadata changed: ' + name)
    archive_path = DATA/'openmic-2018-v1.0.0.tgz'
    with archive_path.open('rb') as stream:
        if hashlib.file_digest(stream, 'md5').hexdigest() != protocol['references']['archive_md5']:
            raise ValueError('archive checksum mismatch')
    meta = {r['sample_key']:r for r in csv.DictReader((DATA/'openmic-2018-metadata.csv').open())}
    annotations = {}
    for row in csv.DictReader((DATA/'openmic-2018-aggregated-labels.csv').open()):
        annotations.setdefault(row['sample_key'], {})[row['instrument']] = row
    old = [r for s in ['development', 'heldout'] for r in read(V2/f'{s}.json')]
    excluded = {key:{r[key] for r in old} for key in ['id', 'group', 'artist']}
    seed = protocol['references']['seed']
    pool = sorted(meta, key=lambda key: hashlib.sha256((seed + key).encode()).hexdigest())
    used_artists = set()
    selected = {}
    for target in protocol['targets']:
        for label, quota_name in [(1, 'positive_per_target'), (0, 'negative_per_target')]:
            count = 0
            for key in pool:
                group = key.split('_')[0]
                artist = meta[key]['artist_id']
                if (key in excluded['id'] or group in excluded['group'] or
                        group in presence.ERRATA or not artist or artist in excluded['artist'] or artist in used_artists):
                    continue
                if presence.known_label(annotations.get(key, {}).get(target)) != label:
                    continue
                selected[key] = (target, label)
                used_artists.add(artist)
                count += 1
                if count == protocol['references'][quota_name]:
                    break
    checksums = dict(csv.reader((DATA/'checksums').read_text().strip().splitlines()[1:]))
    files = {}
    with tarfile.open(archive_path) as archive:
        for member in archive:
            key = Path(member.name).stem
            if member.isfile() and member.name.endswith('.ogg') and key in selected:
                content = archive.extractfile(member).read()
                if hashlib.md5(content).hexdigest() != checksums[key]:
                    raise ValueError('audio member checksum mismatch: ' + key)
                path = DATA/'audio'/f'{key}.ogg'
                if path.exists() and path.read_bytes() != content:
                    raise ValueError('existing source file differs')
                if not path.exists():
                    path.write_bytes(content)
                files[key] = (path, member.name)
    rows = []
    fields = ['track_id', 'artist_id', 'artist_name', 'track_title', 'track_url', 'license_title', 'license_url', 'sample_key', 'start_time']
    for key in sorted(selected):
        target, label = selected[key]
        path, member = files[key]
        info = sf.info(path)
        if abs(info.duration-10.) > .001:
            raise ValueError('unexpected reference duration')
        rows.append(dict(id=key, group=key.split('_')[0], artist=meta[key]['artist_id'],
            primary_target=target, primary_label=label, split='heldout', path=str(path.relative_to(ROOT)),
            member=member, sha256=digest(path), duration=info.duration,
            sample_rate=info.samplerate, channels=info.channels,
            labels={t:presence.known_label(annotations.get(key, {}).get(t)) for t in protocol['original_targets']},
            source_annotations={t:a for t,a in annotations.get(key, {}).items() if t in protocol['original_targets']},
            metadata={f:meta[key][f] for f in fields}))
    check_freshness(rows)
    write(OUT/'heldout.json', rows)
    write(OUT/'reference-provenance.json', dict(protocol_sha256=digest(OUT/'protocol.json'),
        archive_sha256=provenance['archive_sha256'], metadata_sha256=provenance['metadata_sha256'],
        heldout_sha256=digest(OUT/'heldout.json'), excluded_v2_artists=len(excluded['artist']),
        selected=len(rows), primary_coverage={t:{str(y):sum(r['primary_target']==t and r['primary_label']==y for r in rows) for y in [0,1]} for t in protocol['targets']}))


def fit(protocol):
    if (OUT/'thresholds.json').exists():
        raise FileExistsError('thresholds already frozen')
    refs = read(V2/'development.json')
    models = {}
    for model_i, name in enumerate(MODELS):
        artifact = read(V2/f'{name}-development.json')
        predictions = presence.checked_predictions(name, 'development', refs)
        fitted = {t:precision_fit(refs, predictions, t, artifact['vocabulary'].index(mapping[model_i]), protocol['threshold_rule']) for t,mapping in protocol['targets'].items()}
        models[name] = dict(vocabulary=artifact['vocabulary'], targets=fitted,
            development_predictions_sha256=digest(V2/f'{name}-development.json'),
            f1_comparator={t:read(V2/f'{name}-thresholds.json')['thresholds'][t] for t in protocol['targets']})
    write(OUT/'thresholds.json', dict(models=models, protocol_sha256=digest(OUT/'protocol.json'),
        heldout_sha256=digest(OUT/'heldout.json'), development_sha256=digest(V2/'development.json')))


def frozen_inputs():
    preserve()
    protocol = read(OUT/'protocol.json')
    rows = read(OUT/'heldout.json')
    check_freshness(rows)
    frozen = read(OUT/'thresholds.json')
    if (frozen['protocol_sha256'] != digest(OUT/'protocol.json') or
            frozen['heldout_sha256'] != digest(OUT/'heldout.json') or
            frozen['development_sha256'] != digest(V2/'development.json')):
        raise ValueError('frozen inputs changed')
    for name in MODELS:
        if frozen['models'][name]['development_predictions_sha256'] != digest(V2/f'{name}-development.json'):
            raise ValueError('development predictions changed')
    for row in rows:
        if row['primary_target'] not in protocol['targets'] or row['labels'][row['primary_target']] != row['primary_label']:
            raise ValueError('invalid primary stratum label')
    return protocol, rows, frozen


def infer(protocol, name):
    import numpy as np
    path = OUT/f'{name}-heldout.json'
    if path.exists():
        raise FileExistsError('do not overwrite inspected scores')
    protocol, rows, frozen = frozen_inputs()
    # Git freeze is an execution gate, not just a comment in a future report.
    for p in [OUT/'protocol.json', OUT/'heldout.json', OUT/'thresholds.json']:
        relative = str(p.relative_to(ROOT))
        content = subprocess.check_output(['git', 'show', 'HEAD:'+relative], cwd=ROOT)
        if hashlib.sha256(content).hexdigest() != digest(p):
            raise ValueError('commit frozen inputs before inference')
    vocabulary, load, predict, _ = presence.setup_model(name)
    if vocabulary != frozen['models'][name]['vocabulary']:
        raise ValueError('native vocabulary changed')
    artifact = dict(vocabulary=vocabulary, protocol_sha256=digest(OUT/'protocol.json'),
        manifest_sha256=digest(OUT/'heldout.json'), thresholds_sha256=digest(OUT/'thresholds.json'),
        runner_sha256=digest(Path(__file__)), setup_sha256=digest(Path(presence.__file__)),
        models_sha256=digest(ROOT/'benchmarks/classifier-feasibility-v1/models.sha256'), predictions=[])
    # Persist every attempt atomically. A partial ledger is evidence, never a completed run.
    for row in rows:
        started = time.perf_counter()
        try:
            audio_path = ROOT/row['path']
            if digest(audio_path) != row['sha256']:
                raise ValueError('source bytes changed')
            scores = np.asarray(predict(load(audio_path)))
            if scores.shape != (len(vocabulary),) or not np.isfinite(scores).all() or not ((scores>=0)&(scores<=1)).all():
                raise ValueError('invalid native scores')
            result = dict(scores=scores.tolist(), error=None)
        except Exception as exc:
            result = dict(scores=None, error=f'{type(exc).__name__}: {exc}')
        artifact['predictions'].append(dict(id=row['id'],seconds=time.perf_counter()-started,**result))
        write(path, artifact)


def predictions_checked(name, rows, frozen):
    artifact = read(OUT/f'{name}-heldout.json')
    expected = dict(protocol_sha256=digest(OUT/'protocol.json'),manifest_sha256=digest(OUT/'heldout.json'),
                    thresholds_sha256=digest(OUT/'thresholds.json'))
    if any(artifact[k]!=value for k,value in expected.items()):
        raise ValueError('prediction input provenance mismatch')
    if artifact['vocabulary'] != frozen['models'][name]['vocabulary']:
        raise ValueError('prediction vocabulary mismatch')
    ps = {p['id']:p for p in artifact['predictions']}
    if len(ps)!=len(artifact['predictions']) or set(ps)!={r['id'] for r in rows}:
        raise ValueError('incomplete or duplicate prediction ledger')
    for p in ps.values():
        scores=p['scores']
        if (scores is None)!=bool(p['error']):
            raise ValueError('inconsistent failure')
        if scores is not None and (len(scores)!=len(artifact['vocabulary']) or any(not math.isfinite(x) or not 0<=x<=1 for x in scores)):
            raise ValueError('invalid score vector')
    return ps


def assess(metrics, threshold, acceptance):
    m = metrics
    bound = bounds(m['tp'], m['fp'], m['positives'], m['negatives'])
    checks = dict(threshold_fitted=threshold is not None,
        sufficient_positives=m['positives']>=acceptance['minimum_positive'],
        sufficient_negatives=m['negatives']>=acceptance['minimum_negative'],
        no_failures=m['failures']==0, sufficient_predictions=m['predicted']>=acceptance['minimum_predicted'],
        precision_bound=bound['standardized_precision_lower'] is not None and bound['standardized_precision_lower']>=acceptance['precision_lower'],
        recall_bound=bound['tpr_lower'] is not None and bound['tpr_lower']>=acceptance['recall_lower'],
        ranking=m['average_precision'] is not None and m['average_precision']>=acceptance['minimum_ap'])
    if threshold is None:
        disposition='development abstention'
    elif not checks['sufficient_positives'] or not checks['sufficient_negatives']:
        disposition='insufficient evidence'
    elif not checks['no_failures']:
        disposition='inference failure'
    else:
        disposition='reference criteria met; generated-domain validation pending' if all(checks.values()) else 'criterion not met'
    return dict(metrics=m, simultaneous_bounds=bound, checks=checks, disposition=disposition,
        reference_eligible=all(checks.values()), generated_domain_eligible=False)


def summarize(protocol):
    protocol, rows, frozen = frozen_inputs()
    dev = read(V2/'development.json')
    result = {}
    for model_i, name in enumerate(MODELS):
        ps = predictions_checked(name, rows, frozen)
        old_dev = presence.checked_predictions(name,'development',dev)
        vocab = frozen['models'][name]['vocabulary']
        targets = {}
        for target,mapping in protocol['targets'].items():
            index=vocab.index(mapping[model_i])
            fit_result=precision_fit(dev,old_dev,target,index,protocol['threshold_rule'])
            if fit_result!=frozen['models'][name]['targets'][target]:
                raise ValueError('development threshold replay mismatch')
            threshold=fit_result['threshold']
            subset=[r for r in rows if r['primary_target']==target]
            m=presence.measure(subset,ps,target,index,threshold)
            assessed=assess(m,threshold,protocol['acceptance'])
            f1_threshold=frozen['models'][name]['f1_comparator'][target]
            comparator=presence.measure(subset,ps,target,index,f1_threshold)
            targets[target]=dict(threshold=threshold, **assessed, f1_comparator=dict(threshold=f1_threshold,
                metrics=comparator, simultaneous_bounds=bounds(comparator['tp'],comparator['fp'],comparator['positives'],comparator['negatives'])))
        result[name]=targets
    write(OUT/'summary.json',dict(models=result, protocol_sha256=digest(OUT/'protocol.json'),
        thresholds_sha256=digest(OUT/'thresholds.json'),
        untouched_at_inference=True, heldout_now_inspected=True, generated_audio_tested=False,
        other_targets={t:'not tested in v3; retain v2 findings and strings reference gap' for t in protocol['original_targets'] if t not in protocol['targets']}))
    render(result)


def render(result):
    fmt=lambda x:'null' if x is None else f'{x:.3f}'
    lines=['# Precision-focused presence confirmation v3','',
        'Generated by `scripts/validate_precision_screen.py summarize`.','',
        'Primary reference prevalence = 0.5 (120 positive/120 negative per target).',
        'Bounds derive from Bonferroni-adjusted one-sided Clopper-Pearson TPR/FPR components.',
        'They do not establish deployment precision, perfect crowd labels or generated-domain validity.','',
        '| Model | Target | Policy | Threshold | TP/FP/FN | Precision | Recall | Precision lower | Recall lower | AP / AUROC | Pred/known | Disposition |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for name,targets in result.items():
        for t,r in targets.items():
            for policy,x in [('precision',r),('v2 F1 comparator',r['f1_comparator'])]:
                m=x['metrics']; b=x['simultaneous_bounds']
                lines.append(f"| {name} | {t} | {policy} | {fmt(x['threshold'])} | {m['tp']}/{m['fp']}/{m['fn']} | {fmt(m['precision'])} | {fmt(m['recall'])} | {fmt(b['standardized_precision_lower'])} | {fmt(b['tpr_lower'])} | {fmt(m['average_precision'])} / {fmt(m['auroc'])} | {m['predicted']}/{m['known']} | {x.get('disposition','descriptive comparator only')} |")
    lines += ['', 'Other original targets remain in scope: bass, drums and synthesizer retain v2 findings;',
        'strings still needs matched section references. No silent target replacement.',
        'Unknown/non-primary annotations are retained in the manifest and excluded from primary counts.',
        'Full known coverage, nominal Wilson intervals, failures and component bounds are in `summary.json`.']
    (OUT/'metrics.md').write_text('\n'.join(lines)+'\n')


def receipt(protocol):
    frozen_inputs()
    summarize(protocol)
    source_paths=['scripts/validate_precision_screen.py','scripts/validate_instrument_presence.py',
                  'scripts/validate_instrument_classifiers.py','requirements/screening.lock']
    write(OUT/'run.json',dict(revision_before_final_report=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        protocol_sha256=digest(OUT/'protocol.json'), python=platform.python_version(),platform=platform.platform(),
        packages={p:importlib.metadata.version(p) for p in ['essentia-tensorflow','panns-inference','torch','numpy','scipy','librosa','soundfile']},
        source_sha256={p:digest(ROOT/p) for p in source_paths},
        artifacts_sha256={p.name:digest(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='run.json'},
        logs_sha256={name:digest(DATA/(name+'.log')) for name in ['v3-prepare','v3-essentia','v3-panns']},
        runtime={name:dict(attempts=len(ps),failures=sum(bool(p['error']) for p in ps),
            total_clip_seconds=sum(p['seconds'] for p in ps),median_clip_seconds=statistics.median(p['seconds'] for p in ps))
            for name in MODELS for ps in [read(OUT/f'{name}-heldout.json')['predictions']]},
        timing_limits='CPU four threads; model passes may overlap; excludes initialization and serialization.',
        generated_audio_tested=False))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=['planning','prepare','fit','infer','summarize','receipt'])
    parser.add_argument('--model',choices=MODELS)
    args=parser.parse_args()
    preserve()
    protocol=read(OUT/'protocol.json')
    if args.phase=='infer':
        if not args.model:
            parser.error('infer requires --model')
        infer(protocol,args.model)
    else:
        globals()[args.phase](protocol)


if __name__=='__main__':
    main()
