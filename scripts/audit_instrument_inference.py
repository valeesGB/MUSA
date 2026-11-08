#!/usr/bin/env python3
"""Bounded source/configuration audit and paired exploratory duration diagnostics."""
import argparse
import importlib.metadata
import inspect
from pathlib import Path
import platform
import time

from validate_instrument_presence import ROOT, OUT, V1, MODELS, read, setup_model
from validate_instrument_classifiers import digest, save


def audit(name):
    import numpy as np
    import soundfile as sf
    import librosa
    vocab, load, predict, model = setup_model(name)
    references = {s: read(V1/f'{s}.json') for s in ['development','heldout']}
    selected = []
    for split,label in [('development','pia'),('heldout','pia'),('development','org')]:
        selected += [r for r in references[split] if label in r['labels']][:3]
    original = read(V1/f'{name}.json')
    if vocab != original['vocabulary']:
        raise ValueError('v1 vocabulary mismatch')
    saved = {p['id']:p for p in original['predictions']}
    detail = dict(model=name, protocol_sha256=digest(OUT/'protocol.json'),
        v1_predictions_sha256=digest(V1/f'{name}.json'),
        python=platform.python_version(), packages={p:importlib.metadata.version(p) for p in
        ['numpy','librosa','soundfile','torch','panns-inference','essentia-tensorflow']},
        source_hashes={}, checks=[], predictions=[])
    if name == 'panns':
        import torch
        import panns_inference.inference as upstream
        import panns_inference.models as architecture
        import panns_inference.config as config
        for module in [upstream,architecture,config]:
            detail['source_hashes'][module.__name__] = digest(Path(inspect.getfile(module)))
        detail['configuration'] = dict(sample_rate=32000, n_fft=1024, hop=320, mel_bins=64,
            fmin=50, fmax=14000, center=True, pad_mode='reflect', waveform_normalization=False,
            temporal_pooling='max plus mean after convolution', output='sigmoid 527 clipwise',
            short_clip='native; no padding, reflect STFT; pooling has a minimum duration; no claims below 3s')
    else:
        from essentia.standard import TensorflowPredictEffnetDiscogs
        embed, head = model
        discard = TensorflowPredictEffnetDiscogs(graphFilename=str(MODELS/'discogs.pb'),
            output='PartitionedCall:1',batchSize=64,lastBatchMode='same',patchSize=128,
            patchHopSize=62,lastPatchMode='discard')
        default = TensorflowPredictEffnetDiscogs(graphFilename=str(MODELS/'discogs.pb'),
            output='PartitionedCall:1',lastPatchMode='repeat')
        detail['configuration'] = dict(sample_rate=16000, resampleQuality=4,patchSize=128,
            patchHopSize=62,batchSize=64,lastBatchMode='same',lastPatchMode='repeat',
            embedding='PartitionedCall:1',head='model/Sigmoid',aggregation='mean head scores across valid patches')
        detail['metadata_sha256'] = {p:digest(MODELS/p) for p in ['discogs.json','instrument.json']}
    for row in selected:
        path = ROOT/row['path']
        if digest(path) != row['sha256']:
            raise ValueError('changed source audio')
        audio = load(path)
        sr = 32000 if name=='panns' else 16000
        check = dict(id=row['id'], split=row['split'], labels=row['labels'],
            source_sha256=row['sha256'], samples=len(audio), peak=float(np.max(np.abs(audio))),
            rms=float(np.sqrt(np.mean(audio**2))), source_channels=row['channels'])
        full = predict(audio)
        check['v1_replay_max_abs'] = float(np.max(np.abs(full-np.array(saved[row['id']]['scores']))))
        variants = {'whole':audio}
        if name == 'panns':
            decoded, native_sr = sf.read(path, dtype='float32',always_2d=True)
            independent = librosa.resample(decoded.mean(axis=1),orig_sr=native_sr,target_sr=32000,res_type='soxr_hq')
            check['decode_channel_mean_resample_max_abs'] = float(np.max(np.abs(audio-independent)))
            with torch.no_grad():
                direct = model.model(torch.from_numpy(audio[None,:]),None)['clipwise_output'].numpy()[0]
            check['direct_forward_max_abs'] = float(np.max(np.abs(full-direct)))
            check['eval_mode'] = not model.model.training
        else:
            patches = embed(audio)
            scores = head(patches)
            check['embedding_shape'] = list(patches.shape)
            check['head_shape'] = list(scores.shape)
            check['default_explicit_embedding_max_abs'] = float(np.max(np.abs(patches-default(audio))))
            check['mean_aggregation_max_abs'] = float(np.max(np.abs(full-scores.mean(axis=0))))
            try:
                short = head(discard(audio))
                check['discard_patch_count'] = len(short)
                detail['predictions'].append(dict(id=row['id'],variant='discard_last_patch',scores=short.mean(axis=0).tolist(),error=None))
            except Exception as exc:
                detail['predictions'].append(dict(id=row['id'],variant='discard_last_patch',scores=None,error=f'{type(exc).__name__}: {exc}'))
        if row['split']=='heldout':
            n = 3*sr
            variants.update(first3=audio[:n], center3=audio[(len(audio)-n)//2:(len(audio)+n)//2],last3=audio[-n:])
        else:
            n = 10*sr
            variants.update(repeat10=np.tile(audio, math_ceil(n/len(audio)))[:n],
                zero10=np.pad(audio,(0,max(0,n-len(audio))))[:n])
        for variant, wave in variants.items():
            started = time.perf_counter()
            try:
                scores = full if variant=='whole' else predict(wave)
                result = dict(scores=np.asarray(scores).tolist(),error=None)
            except Exception as exc:
                result = dict(scores=None,error=f'{type(exc).__name__}: {exc}')
            detail['predictions'].append(dict(id=row['id'],variant=variant,samples=len(wave),
                seconds=time.perf_counter()-started,**result))
        detail['checks'].append(check)
        save(OUT/f'{name}-inference-audit.json',detail)
    print(name, 'audit complete', len(detail['checks']), 'source clips')


def math_ceil(x):
    import math
    return math.ceil(x)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',choices=['essentia','panns'])
    audit(p.parse_args().model)
