#!/usr/bin/env python3
"""Bounded TASK-027 reference preparation, inference and offline metric replay.

Run with the isolated requirements/screening.lock environment. Audio/models remain
under ignored data/. See the experiment record for download commands and caveats.
"""
import argparse
import csv
import hashlib
import json
import math
import statistics
import re
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / 'benchmarks/classifier-feasibility-v1'
DATA = ROOT / 'data/raw/classifier-feasibility'
MODELS = ROOT / 'data/models/screening'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def ordered(names, seed):
    return sorted(names, key=lambda n: hashlib.sha256((seed + n).encode()).hexdigest())


def prepare(protocol):
    from remotezip import RemoteZip
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    import soundfile as sf

    # Freeze membership before inference; no prediction-dependent selection.
    session = requests.Session()
    session.mount('https://', HTTPAdapter(max_retries=Retry(
        total=5, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504])))
    base = 'https://zenodo.org/records/1290750/files/'
    rows = []
    with RemoteZip(base + protocol['development_archive'], session=session) as archive:
        names = [n for n in archive.namelist() if n.endswith('.wav')]
        for label in protocol['reference_labels']:
            seen = set()
            selected = []
            for name in ordered([n for n in names if f'/{label}/' in n], protocol['seed']):
                group = name.rsplit('__', 1)[0]
                if group not in seen:
                    seen.add(group)
                    selected.append(name)
                if len(selected) == protocol['development_per_class']:
                    break
            for name in selected:
                rows.append(materialize(archive, name, [label], 'development',
                                        protocol['development_archive'], sf))
    archive_path = DATA / protocol['heldout_archive']
    with archive_path.open('rb') as stream:
        checksum = hashlib.file_digest(stream, 'md5').hexdigest()
    if checksum != '5a2e65520dcedada565dff2050bb2a56':
        raise ValueError('held-out archive checksum mismatch')
    with zipfile.ZipFile(archive_path) as archive:
        members = set(archive.namelist())
        labels = {n: archive.read(n).decode().split() for n in members
                  if n.endswith('.txt') and n[:-4] + '.wav' in members
                  and '__MACOSX/' not in n}
        counts = dict.fromkeys(protocol['reference_labels'], 0)
        groups = set()
        for name in ordered(list(labels), protocol['seed']):
            targets = labels[name]
            if not set(targets) <= set(counts):
                raise ValueError(f'unknown IRMAS label: {targets}')
            group = re.sub(r'-\d+\.txt$', '', name)
            if group in groups or not any(counts[t] < protocol['heldout_minimum_per_class'] for t in targets):
                continue
            groups.add(group)
            row = materialize(archive, name[:-4] + '.wav', targets, 'heldout',
                              protocol['heldout_archive'], sf)
            row['annotation_member'] = name
            row['annotation_sha256'] = hashlib.sha256(archive.read(name)).hexdigest()
            rows.append(row)
            for target in targets:
                counts[target] += 1
            if all(n >= protocol['heldout_minimum_per_class'] for n in counts.values()):
                break
    # Keep shortages rather than filling from another source/class.
    for split in ['development', 'heldout']:
        save(ARTIFACTS / f'{split}.json', [r for r in rows if r['split'] == split])
    save(ARTIFACTS / 'reference_coverage.json', counts)


def materialize(archive, member, labels, split, source, sf):
    identity = hashlib.sha256((source + member).encode()).hexdigest()[:20]
    path = DATA / 'audio' / f'{identity}.wav'
    path.parent.mkdir(parents=True, exist_ok=True)
    # ZIP read validates each member CRC, even when downloading by HTTP Range.
    import zlib
    if not path.exists() or zlib.crc32(path.read_bytes()) != archive.getinfo(member).CRC:
        path.write_bytes(archive.read(member))
    info = sf.info(path)
    return dict(id=identity, split=split, archive=source, member=member,
                labels=labels, path=str(path.relative_to(ROOT)), sha256=digest(path),
                duration=info.duration, sample_rate=info.samplerate,
                channels=info.channels)


def infer(protocol, model_name):
    import os
    os.environ['CUDA_VISIBLE_DEVICES'] = ''
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
    os.environ['OMP_NUM_THREADS'] = '4'
    os.environ['TF_NUM_INTRAOP_THREADS'] = '4'
    os.environ['TF_NUM_INTEROP_THREADS'] = '1'
    import numpy as np
    import librosa
    started = time.perf_counter()
    if model_name == 'essentia':
        from essentia.standard import MonoLoader, TensorflowPredictEffnetDiscogs, TensorflowPredict2D
        embed = TensorflowPredictEffnetDiscogs(graphFilename=str(MODELS / 'discogs.pb'),
                    output='PartitionedCall:1', lastPatchMode='repeat')
        head = TensorflowPredict2D(graphFilename=str(MODELS / 'instrument.pb'), output='model/Sigmoid')
        vocabulary = json.loads((MODELS / 'instrument.json').read_text())['classes']
        model_paths = ['discogs.pb', 'instrument.pb', 'discogs.json', 'instrument.json']
        def predict(path):
            audio = MonoLoader(filename=str(path), sampleRate=16000, resampleQuality=4)()
            return np.mean(head(embed(audio)), axis=0)
    else:
        # Upstream imports labels from this cache and otherwise invokes wget.
        cache = Path.home() / 'panns_data/class_labels_indices.csv'
        if not cache.exists() or digest(cache) != digest(MODELS / 'classes.csv'):
            raise ValueError('Install the pinned classes.csv in ~/panns_data first (see experiment).')
        import torch
        torch.set_num_threads(4)
        from panns_inference import AudioTagging
        vocabulary = [r['display_name'] for r in csv.DictReader((MODELS / 'classes.csv').open())]
        model = AudioTagging(checkpoint_path=str(MODELS / 'Cnn14.pth'), device='cpu')
        model_paths = ['Cnn14.pth', 'classes.csv']
        def predict(path):
            audio, _ = librosa.load(path, sr=32000, mono=True, res_type='soxr_hq')
            return model.inference(audio[None, :])[0][0]
    init_seconds = time.perf_counter() - started
    predictions = []
    for split in ['development', 'heldout']:
        for row in json.loads((ARTIFACTS / f'{split}.json').read_text()):
            started = time.perf_counter()
            result = dict(id=row['id'], split=split)
            try:
                path = ROOT / row['path']
                if digest(path) != row['sha256']:
                    raise ValueError('reference audio hash mismatch')
                scores = np.asarray(predict(path))
                if scores.shape != (len(vocabulary),) or not np.isfinite(scores).all():
                    raise ValueError('invalid classifier output')
                result.update(scores=scores.tolist(), error=None)
            except Exception as exc:
                result.update(scores=None, error=f'{type(exc).__name__}: {exc}')
            result['seconds'] = time.perf_counter() - started
            predictions.append(result)
            # Save every attempt including errors; interrupted runs leave a partial ledger.
            save(ARTIFACTS / f'{model_name}.json', dict(
                vocabulary=vocabulary, predictions=predictions,
                init_seconds=init_seconds, device='cpu',
                protocol_sha256=digest(ARTIFACTS / 'protocol.json'),
                manifests={s: digest(ARTIFACTS / f'{s}.json') for s in ['development', 'heldout']},
                models={p: digest(MODELS / p) for p in model_paths}))
            print(model_name, split, row['id'], result['error'], flush=True)


def metrics(rows, predictions, label, index, threshold):
    tp = fp = fn = predicted = failures = 0
    positives = sum(label in r['labels'] for r in rows)
    for row in rows:
        p = predictions[row['id']]
        positive = label in row['labels']
        if p['error']:
            failures += 1
        hit = p['scores'] is not None and p['scores'][index] >= threshold
        tp += bool(hit and positive)
        fp += bool(hit and not positive)
        fn += bool(not hit and positive)
        predicted += bool(hit)
    precision = tp / predicted if predicted else None
    recall = tp / positives if positives else None
    return dict(tp=tp, fp=fp, fn=fn, positives=positives, predicted=predicted,
                precision=precision, recall=recall,
                f1=2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.,
                predicted_fraction=predicted / len(rows),
                successful_fraction=(len(rows) - failures) / len(rows), failures=failures)


def summarize(protocol):
    references = {s: json.loads((ARTIFACTS / f'{s}.json').read_text()) for s in ['development', 'heldout']}
    if set(r['sha256'] for r in references['development']) & set(r['sha256'] for r in references['heldout']):
        raise ValueError('duplicate audio across splits')
    summary = {}
    for model_index, model_name in enumerate(['essentia', 'panns']):
        artifact = json.loads((ARTIFACTS / f'{model_name}.json').read_text())
        if artifact['protocol_sha256'] != digest(ARTIFACTS / 'protocol.json'):
            raise ValueError('protocol changed after inference')
        for s in references:
            if artifact['manifests'][s] != digest(ARTIFACTS / f'{s}.json'):
                raise ValueError('manifest changed after inference')
        predictions = {p['id']: p for p in artifact['predictions']}
        expected = {r['id'] for rows in references.values() for r in rows}
        if set(predictions) != expected or len(predictions) != len(artifact['predictions']):
            raise ValueError('incomplete or duplicated prediction ledger')
        for split, rows in references.items():
            for row in rows:
                prediction = predictions[row['id']]
                scores = prediction['scores']
                if prediction.get('split', split) != split:
                    raise ValueError('prediction split mismatch')
                if scores is not None and (len(scores) != len(artifact['vocabulary']) or
                        any(not math.isfinite(v) or not 0 <= v <= 1 for v in scores)):
                    raise ValueError('invalid saved classifier scores')
                if (scores is None) != bool(prediction['error']):
                    raise ValueError('inconsistent prediction failure')
        results = {}
        for label, mapping in protocol['reference_labels'].items():
            index = artifact['vocabulary'].index(mapping[model_index])
            # Threshold choice reads development references only.
            threshold = max(protocol['threshold_grid'], key=lambda t: (
                metrics(references['development'], predictions, label, index, t)['f1'], t))
            results[label] = dict(threshold=threshold, **{
                s: metrics(rows, predictions, label, index, threshold) for s, rows in references.items()})
        summary[model_name] = dict(classes=results, init_seconds=artifact['init_seconds'],
            inference_seconds=sum(p['seconds'] for p in artifact['predictions']),
            predictions_sha256=digest(ARTIFACTS / f'{model_name}.json'),
            runtime_by_split={s: dict(
                clips=len(rows), audio_seconds=sum(r.get('duration', 0) for r in rows),
                total_seconds=sum(predictions[r['id']]['seconds'] for r in rows),
                median_seconds=statistics.median(predictions[r['id']]['seconds'] for r in rows))
                for s, rows in references.items()})
    save(ARTIFACTS / 'summary.json', dict(models=summary, decision='no-go', eligible_targets=[],
        reason=protocol['decision'], protocol_sha256=digest(ARTIFACTS / 'protocol.json')))
    lines = ['# Annotation-agreement diagnostics', '',
        'Generated by `scripts/validate_instrument_classifiers.py summarize`.', '',
        'P/R = precision/recall; pred/N = predicted fraction of all split references.',
        'See the experiment for label-coverage and absence-label limitations.', '',
        '| Model | IRMAS label | Threshold | Dev P/R | Dev pred/N | Held-out P/R | Held-out pred/N |',
        '| --- | --- | --- | --- | --- | --- | --- |']
    def pr(result):
        return '/'.join('null' if result[k] is None else f'{result[k]:.3f}'
                        for k in ['precision', 'recall'])
    for name, result in summary.items():
        for label, values in result['classes'].items():
            dev, test = values['development'], values['heldout']
            lines.append(f"| {name} | {label} | {values['threshold']} | {pr(dev)} | "
                f"{dev['predicted']}/{len(references['development'])} | {pr(test)} | "
                f"{test['predicted']}/{len(references['heldout'])} |")
    (ARTIFACTS / 'metrics.md').write_text('\n'.join(lines) + '\n')



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['prepare', 'essentia', 'panns', 'summarize'])
    args = parser.parse_args()
    protocol = json.loads((ARTIFACTS / 'protocol.json').read_text())
    if args.phase == 'prepare':
        prepare(protocol)
    elif args.phase == 'summarize':
        summarize(protocol)
    else:
        infer(protocol, args.phase)


if __name__ == '__main__':
    main()
