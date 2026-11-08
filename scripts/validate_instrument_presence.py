#!/usr/bin/env python3
"""Version 2 presence assessment. Never writes v1. See v2/protocol.json."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import statistics
import tarfile
import time

try:
    from .validate_instrument_classifiers import digest, save
except ImportError:  # Direct command-line execution
    from validate_instrument_classifiers import digest, save

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'benchmarks/classifier-feasibility-v2'
V1 = ROOT / 'benchmarks/classifier-feasibility-v1'
DATA = ROOT / 'data/raw/openmic-2018'
MODELS = ROOT / 'data/models/screening'
ERRATA = {'071826', '071827', '087435', '095253', '095259', '095263',
          '102144', '113025', '113604', '138485'}


def read(path):
    return json.loads(path.read_text())


def known_label(row):
    """Sparse crowd labels: missing and ambiguous labels remain unknown."""
    if row is None or int(row['num_responses']) < 3:
        return None
    value = float(row['relevance'])
    return 1 if value >= .8 else 0 if value <= .2 else None


def wilson(k, n):
    if not n:
        return None
    z = 1.959963984540054
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return [max(0., c-h), min(1., c+h)]


def ranking(pairs):
    """Tie-aware AUROC and step-integrated average precision (not trapezoidal)."""
    pos = sum(y for y, _ in pairs)
    neg = len(pairs) - pos
    if not pos or not neg:
        return dict(auroc=None, average_precision=None)
    groups = {}
    for y, s in pairs:
        groups.setdefault(s, []).append(y)
    tp = fp = 0
    ap = auc = 0.
    for score in sorted(groups, reverse=True):
        p = sum(groups[score])
        n = len(groups[score]) - p
        ap += p / pos * (tp + p) / (tp + fp + p + n)
        auc += n * (tp + .5 * p)
        tp += p
        fp += n
    return dict(auroc=auc/(pos*neg), average_precision=ap)


def measure(rows, predictions, target, index, threshold):
    known = [r for r in rows if r['labels'].get(target) is not None]
    pairs = []
    tp = fp = fn = tn = failures = unknown_predicted = 0
    for row in rows:
        pred = predictions[row['id']]
        score = None if pred['scores'] is None else pred['scores'][index]
        y = row['labels'].get(target)
        hit = score is not None and threshold is not None and score >= threshold
        if y is None:
            unknown_predicted += bool(hit)
            continue
        failures += score is None
        if score is not None:
            pairs.append((y, score))
        tp += bool(hit and y)
        fp += bool(hit and not y)
        fn += bool(not hit and y)
        tn += bool(not hit and not y)
    n = len(known)
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, known=n, unknown=len(rows)-n,
        positives=tp+fn, negatives=fp+tn, predicted=tp+fp, failures=failures,
        precision=tp/(tp+fp) if tp+fp else None,
        recall=tp/(tp+fn) if tp+fn else None,
        f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.,
        precision_ci95=wilson(tp, tp+fp), recall_ci95=wilson(tp, tp+fn),
        known_fraction=n/len(rows) if rows else None,
        predicted_fraction_known=(tp+fp)/n if n else None,
        unknown_predicted=unknown_predicted, ranking_scored=len(pairs),
        **ranking(pairs))


def fit(rows, predictions, target, index):
    labeled = [r for r in rows if r['labels'].get(target) is not None]
    if set(r['labels'][target] for r in labeled) != {0, 1}:
        return None
    candidates = {0., 1.}
    candidates.update(predictions[r['id']]['scores'][index] for r in labeled
                      if predictions[r['id']]['scores'] is not None)
    return max(candidates, key=lambda t: (measure(rows, predictions, target, index, t)['f1'], t))


def validate_split(rows_by_split):
    for key in ['id', 'group', 'artist', 'sha256']:
        a, b = ({r[key] for r in rows_by_split[s]} for s in ['development', 'heldout'])
        if a & b:
            raise ValueError(f'cross-split {key} overlap')
    for rows in rows_by_split.values():
        if len({r['id'] for r in rows}) != len(rows):
            raise ValueError('duplicate reference ID')


def prepare(protocol):
    import soundfile as sf
    archive_path = DATA / 'openmic-2018-v1.0.0.tgz'
    with archive_path.open('rb') as f:
        if hashlib.file_digest(f, 'md5').hexdigest() != protocol['archive_md5']:
            raise ValueError('OpenMIC archive checksum mismatch')
    # Select explicit names, never extract untrusted paths.
    wanted = ['openmic-2018-aggregated-labels.csv', 'openmic-2018-metadata.csv', 'checksums']
    metadata = {}
    with tarfile.open(archive_path) as archive:
        for member in archive:
            name = Path(member.name).name
            if member.isfile() and name in wanted:
                metadata[name] = archive.extractfile(member).read()
            elif member.isfile() and member.name.endswith('/checksums/openmic-2018-audio.csv'):
                metadata['checksums'] = metadata.get('checksums', b'') + archive.extractfile(member).read() + b'\n'
    for name in wanted:
        (DATA / name).write_bytes(metadata[name])
    annotations = {}
    for row in csv.DictReader(io.StringIO(metadata[wanted[0]].decode())):
        annotations.setdefault(row['sample_key'], {})[row['instrument']] = row
    meta = {r['sample_key']: r for r in csv.DictReader(io.StringIO(metadata[wanted[1]].decode()))}
    seed = protocol['seed']
    def hashed(s):
        return hashlib.sha256((seed+s).encode()).hexdigest()
    pools = {s: [] for s in ['development', 'heldout']}
    for key, row in meta.items():
        if key.split('_')[0] in ERRATA or not row['artist_id']:
            continue
        split = 'development' if int(hashed(row['artist_id']), 16) % 10 < 7 else 'heldout'
        pools[split].append(key)
    selected = {}
    for split, pool in pools.items():
        artists = set()
        keys = set()
        for target in protocol['targets']:
            if target == 'strings':
                continue
            for label in [1, 0]:
                count = sum(known_label(annotations.get(k, {}).get(target)) == label for k in keys)
                for key in sorted(pool, key=hashed):
                    if count >= 30:
                        break
                    artist = meta[key]['artist_id']
                    if artist in artists or known_label(annotations.get(key, {}).get(target)) != label:
                        continue
                    keys.add(key)
                    artists.add(artist)
                    count += 1
        selected[split] = sorted(keys)
    keys = {k for values in selected.values() for k in values}
    files = {}
    with tarfile.open(archive_path) as archive:
        for member in archive:
            if member.name.endswith('.ogg') and Path(member.name).stem in keys:
                key = Path(member.name).stem
                path = DATA / 'audio' / (key + '.ogg')
                path.parent.mkdir(exist_ok=True)
                content = archive.extractfile(member).read()
                path.write_bytes(content)
                files[key] = (path, member.name, hashlib.md5(content).hexdigest())
    checksums = metadata['checksums'].decode()
    result = {}
    for split, values in selected.items():
        rows = []
        for key in values:
            path, member, md5 = files[key]
            if not any(md5 in line and line.split(',')[0] == key for line in checksums.splitlines()):
                raise ValueError(f'OpenMIC member checksum missing/mismatch: {key}')
            info = sf.info(path)
            rows.append(dict(id=key, group=key.split('_')[0], artist=meta[key]['artist_id'],
                split=split, path=str(path.relative_to(ROOT)), member=member, sha256=digest(path),
                duration=info.duration, sample_rate=info.samplerate, channels=info.channels,
                labels={t: known_label(annotations.get(key, {}).get(t)) for t in protocol['targets']},
                source_annotations=annotations.get(key, {}), metadata=meta[key]))
        result[split] = rows
    validate_split(result)
    for split, rows in result.items():
        save(OUT / f'{split}.json', rows)
    save(OUT / 'reference-provenance.json', dict(archive_sha256=digest(archive_path),
        metadata_sha256={n: digest(DATA/n) for n in wanted}, protocol_sha256=digest(OUT/'protocol.json'),
        coverage={s: {t: {str(y):sum(r['labels'][t] == y for r in rows) for y in [0,1,None]}
                        for t in protocol['targets']} for s,rows in result.items()}))


def setup_model(name):
    os.environ.update(CUDA_VISIBLE_DEVICES='', TF_CPP_MIN_LOG_LEVEL='3', OMP_NUM_THREADS='4',
                      TF_NUM_INTRAOP_THREADS='4', TF_NUM_INTEROP_THREADS='1')
    import numpy as np
    import librosa
    # Verify pinned bytes before deserializing model/checkpoint.
    for line in (V1 / 'models.sha256').read_text().splitlines():
        expected, relative = line.split(maxsplit=1)
        if digest(ROOT / relative.strip()) != expected:
            raise ValueError('model hash mismatch: ' + relative)
    if name == 'essentia':
        from essentia.standard import MonoLoader, TensorflowPredictEffnetDiscogs, TensorflowPredict2D
        embed = TensorflowPredictEffnetDiscogs(graphFilename=str(MODELS/'discogs.pb'),
            output='PartitionedCall:1', batchSize=64, lastBatchMode='same',
            patchSize=128, patchHopSize=62, lastPatchMode='repeat')
        head = TensorflowPredict2D(graphFilename=str(MODELS/'instrument.pb'), output='model/Sigmoid')
        vocab = read(MODELS/'instrument.json')['classes']
        def load(path):
            return MonoLoader(filename=str(path), sampleRate=16000, resampleQuality=4)()
        def predict(audio):
            return np.mean(head(embed(audio)), axis=0)
        return vocab, load, predict, (embed, head)
    import torch
    torch.set_num_threads(4)
    if digest(Path.home()/'panns_data/class_labels_indices.csv') != digest(MODELS/'classes.csv'):
        raise ValueError('PANNs cache label mismatch')
    from panns_inference import AudioTagging
    model = AudioTagging(checkpoint_path=str(MODELS/'Cnn14.pth'), device='cpu')
    table = list(csv.DictReader((MODELS/'classes.csv').open()))
    if [int(r['index']) for r in table] != list(range(527)):
        raise ValueError('AudioSet index order mismatch')
    vocab = [r['display_name'] for r in table]
    if vocab != model.labels:
        raise ValueError('PANNs label order mismatch')
    def load(path):
        return librosa.load(path, sr=32000, mono=True, res_type='soxr_hq')[0]
    def predict(audio):
        return model.inference(audio[None, :])[0][0]
    return vocab, load, predict, model


def infer(protocol, name, split):
    import numpy as np
    if (OUT/f'{name}-{split}.json').exists():
        raise FileExistsError('Preserve inspected scores; use a new version for another run')
    refs = {s: read(OUT/f'{s}.json') for s in ['development','heldout']}
    validate_split(refs)
    if split == 'heldout':
        frozen = read(OUT/f'{name}-thresholds.json')
        if frozen['development_predictions_sha256'] != digest(OUT/f'{name}-development.json'):
            raise ValueError('development changed after threshold freeze')
        if frozen['protocol_sha256'] != digest(OUT/'protocol.json'):
            raise ValueError('protocol changed after threshold freeze')
        if frozen['manifests'] != {s:digest(OUT/f'{s}.json') for s in refs}:
            raise ValueError('reference manifests changed after threshold freeze')
    vocab, load, predict, _ = setup_model(name)
    ledger = dict(vocabulary=vocab, protocol_sha256=digest(OUT/'protocol.json'),
        manifest_sha256=digest(OUT/f'{split}.json'),
        models_sha256=digest(V1/'models.sha256'),
        runner_sha256=digest(Path(__file__)), predictions=[])
    for row in refs[split]:
        started = time.perf_counter()
        try:
            path = ROOT / row['path']
            if digest(path) != row['sha256']:
                raise ValueError('audio hash mismatch')
            scores = np.asarray(predict(load(path)))
            if scores.shape != (len(vocab),) or not np.isfinite(scores).all() or not ((scores>=0)&(scores<=1)).all():
                raise ValueError('invalid output')
            result = dict(scores=scores.tolist(), error=None)
        except Exception as exc:
            result = dict(scores=None, error=f'{type(exc).__name__}: {exc}')
        ledger['predictions'].append(dict(id=row['id'], seconds=time.perf_counter()-started, **result))
        save(OUT/f'{name}-{split}.json', ledger)
    if split == 'development':
        predictions = checked_predictions(name, split, refs[split])
        thresholds = {t: fit(refs[split], predictions, t, vocab.index(m[0 if name=='essentia' else 1]))
                      for t,m in protocol['targets'].items()}
        save(OUT/f'{name}-thresholds.json', dict(thresholds=thresholds,
            development_predictions_sha256=digest(OUT/f'{name}-development.json'),
            manifests={s:digest(OUT/f'{s}.json') for s in refs},
            protocol_sha256=digest(OUT/'protocol.json')))


def checked_predictions(name, split, rows):
    a = read(OUT/f'{name}-{split}.json')
    if a['manifest_sha256'] != digest(OUT/f'{split}.json') or a['protocol_sha256'] != digest(OUT/'protocol.json'):
        raise ValueError('changed inference inputs')
    predictions = {p['id']:p for p in a['predictions']}
    if len(predictions) != len(a['predictions']) or set(predictions) != {r['id'] for r in rows}:
        raise ValueError('incomplete/duplicate predictions')
    for p in predictions.values():
        scores = p['scores']
        if (scores is None) != bool(p['error']):
            raise ValueError('inconsistent failure')
        if scores is not None and (len(scores)!=len(a['vocabulary']) or
                any(not math.isfinite(x) or not 0<=x<=1 for x in scores)):
            raise ValueError('invalid score vector')
    return predictions


def summarize(protocol):
    refs = {s:read(OUT/f'{s}.json') for s in ['development','heldout']}
    validate_split(refs)
    results = {}
    for name in ['essentia','panns']:
        audit = read(OUT/f'{name}-inference-audit.json')
        fields = ['v1_replay_max_abs', 'direct_forward_max_abs', 'decode_channel_mean_resample_max_abs'] if name=='panns' else ['v1_replay_max_abs', 'default_explicit_embedding_max_abs', 'mean_aggregation_max_abs']
        audit_passed = (len(audit['checks'])==9 and
            audit['protocol_sha256']==digest(OUT/'protocol.json') and
            all(all(c[f]<=1e-6 for f in fields) for c in audit['checks']) and
            all(not p['error'] for p in audit['predictions']))
        vocab = read(OUT/f'{name}-development.json')['vocabulary']
        if vocab != read(OUT/f'{name}-heldout.json')['vocabulary']:
            raise ValueError('vocabulary changed')
        frozen = read(OUT/f'{name}-thresholds.json')
        if (frozen['development_predictions_sha256'] != digest(OUT/f'{name}-development.json') or
                frozen['protocol_sha256'] != digest(OUT/'protocol.json') or
                frozen['manifests'] != {s:digest(OUT/f'{s}.json') for s in refs}):
            raise ValueError('threshold provenance mismatch')
        predictions = {s:checked_predictions(name,s,rows) for s,rows in refs.items()}
        classes = {}
        for t,m in protocol['targets'].items():
            index = vocab.index(m[0 if name=='essentia' else 1])
            threshold = frozen['thresholds'][t]
            if threshold != fit(refs['development'], predictions['development'], t, index):
                raise ValueError('threshold replay mismatch')
            metrics = {s:measure(rows,predictions[s],t,index,threshold) for s,rows in refs.items()}
            support = all(v['positives']>=30 and v['negatives']>=30 for v in metrics.values())
            h = metrics['heldout']
            failures = sum(p['scores'] is None for ps in predictions.values() for p in ps.values())
            passed = (audit_passed and support and not failures and h['predicted']>=20 and
                h['precision_ci95'][0]>=.8 and h['recall_ci95'][0]>=.6 and h['average_precision']>=.8)
            classes[t] = dict(threshold=threshold, splits=metrics, inference_audit_passed=audit_passed,
                disposition='reference-domain criteria met; generated domain unvalidated' if passed else
                'insufficient evidence' if not support else 'criterion not met',
                eligible_for_generated_screen=False)
        results[name] = classes
    save(OUT/'summary.json', dict(models=results, protocol_sha256=digest(OUT/'protocol.json'),
        inference_audit_required=True, generated_audio_tested=False))


def exploratory(protocol):
    """v1 labels are predominant, so these numbers are annotation agreement only."""
    original = read(V1/'protocol.json')
    refs = {s:read(V1/f'{s}.json') for s in ['development','heldout']}
    results = {}
    for model_i,name in enumerate(['essentia','panns']):
        a = read(V1/f'{name}.json')
        ps = {p['id']:p for p in a['predictions']}
        classes = {}
        for label,mapping in original['reference_labels'].items():
            idx = a['vocabulary'].index(mapping[model_i])
            dev = [dict(id=r['id'],labels={label:int(label in r['labels'])}) for r in refs['development']]
            threshold = fit(dev,ps,label,idx)
            classes[label] = dict(expanded_development_threshold=threshold)
            for split,rows in refs.items():
                converted = [dict(id=r['id'],labels={label:int(label in r['labels'])}) for r in rows]
                values = {str(y): [ps[r['id']]['scores'][idx] for r in converted if r['labels'][label]==y] for y in [0,1]}
                classes[label][split] = dict(annotation_agreement=measure(converted,ps,label,idx,threshold),
                    score_distribution={y:dict(n=len(v),minimum=min(v),median=statistics.median(v),maximum=max(v)) for y,v in values.items()})
        results[name] = classes
    save(OUT/'v1-exploratory.json', dict(state='exploratory inspected v1; unlisted labels are not acoustic absence',models=results))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('phase',choices=['prepare','infer','summarize','exploratory'])
    p.add_argument('--model',choices=['essentia','panns'])
    p.add_argument('--split',choices=['development','heldout'])
    args = p.parse_args()
    protocol = read(OUT/'protocol.json')
    if args.phase == 'infer':
        if not args.model or not args.split:
            p.error('infer needs --model and --split')
        infer(protocol,args.model,args.split)
    else:
        globals()[args.phase](protocol)


if __name__ == '__main__':
    main()
