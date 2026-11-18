"""Evaluate frozen duration/tempo measurements on RM-004 controls."""
import argparse
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import time
import wave

import librosa
import numpy as np
import soundfile as sf

from musa.retrieval import acoustics
from musa.retrieval.contracts import configuration_hash
from scripts.automatic_controls_v1 import wav, write_rows

BUDGET = 500


def observe(control, field, method, variant, observed, reference, basis, values, reason=None):
    return dict(
        run_id='rm004-automatic-evaluation-v1', id=control['id'], field=field,
        method_sha256=configuration_hash(method), variant=variant, text_set=None,
        original_audio_sha256=control['audio_sha256'], observed_audio_sha256=observed,
        split=control['split'], group=control['group'], kind=control['kind'],
        condition=control['recipe'], reference_value=reference, reference_basis=basis,
        state='available' if reason is None else 'unavailable', reason=reason, observations=values,
    )


def duration(raw, audio, rate, reference):
    with wave.open(BytesIO(raw)) as header:
        actual = dict(rate=header.getframerate(), frames=header.getnframes(),
                      channels=header.getnchannels())
    decoded = dict(rate=rate, frames=len(audio), channels=audio.shape[1])
    if actual != decoded:
        raise ValueError('WAV header and decoder disagree')
    seconds = len(audio) / rate
    error = seconds - reference['frames'] / reference['rate']
    return dict(seconds=seconds, signed_error=error, absolute_error=abs(error),
                format=actual, exact_format=actual == reference,
                match=abs(error) <= 1 / reference['rate'])


def tempo_metrics(value, target):
    if value is None or not np.isfinite(value) or value <= 0:
        raise ValueError('tempo is not finite and positive')
    metrics = dict(estimated_bpm=value)
    if target is not None:
        error = value - target
        hits = {name: abs(value - bpm) <= .04 * bpm for name, bpm in
                (('direct', target), ('half', target/2), ('double', target*2))}
        metrics.update(signed_error=error, absolute_error=abs(error), **hits,
                       metrical=any(hits.values()),
                       octave=(not hits['direct'] and (hits['half'] or hits['double'])))
    return metrics


def collect(root, controls, start):
    baseline = acoustics.configuration()
    unneeded = {f: {'value': 0} for f in acoustics.FIELDS if f != 'estimated_bpm'}
    policy = dict(method='stdlib wave and libsndfile duration', libsndfile=sf.__libsndfile_version__)
    for control in controls:
        raw = (root / control['path']).read_bytes()
        original_hash = sha256(raw).hexdigest()
        if original_hash != control['audio_sha256']:
            raise ValueError(f"control digest mismatch: {control['id']}")
        audio, rate = sf.read(BytesIO(raw), dtype='float64', always_2d=True)
        reference = control['format']
        value = duration(raw, audio, rate, reference)
        yield observe(control, 'duration', policy, 'original', original_hash, reference,
                      'known PCM frame count, rate and channels', value)
        if control['kind'] not in ('timing', 'edge'):
            continue
        target = control['references']['bpm']
        for variant, prior in [('original', 120), ('prior-80', 80), ('prior-140', 140)] + (
                [('gain-half', 120)] if control['kind'] == 'timing' else []):
            cfg = deepcopy(baseline)
            cfg['tempo']['start_bpm'] = prior
            observed = original_hash
            result = None
            reason = None
            if time.process_time() - start >= BUDGET:
                reason = 'Timing CPU allocation exhausted.'
                if variant == 'gain-half':
                    observed = None
            else:
                source = audio
                if variant == 'gain-half':
                    transformed = wav(audio * .5, rate)
                    observed = sha256(transformed).hexdigest()
                    source, _ = sf.read(BytesIO(transformed), dtype='float64', always_2d=True)
                mono = source.mean(axis=1)
                if rate != baseline['resample']['sr']:
                    mono = librosa.resample(mono, orig_sr=rate, target_sr=22050,
                                            res_type='soxr_hq', fix=True, scale=False)
                estimate = acoustics.measure(mono, cfg, previous=unneeded)['estimated_bpm']
                reason = estimate['failure_reason']
                if reason is None:
                    result = tempo_metrics(estimate['value'], target)
            basis = 'nominal construction grid' if target is not None else 'no single BPM target'
            yield observe(control, 'tempo', cfg, variant, observed, target, basis, result, reason)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--split', required=True, choices=('development', 'held_out', 'shared'))
    args = parser.parse_args()
    start = time.process_time()
    controls = [json.loads(line) for line in (args.controls/'controls.jsonl').read_text().splitlines()]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8'):
        pass
    write_rows(args.output, collect(args.controls, [r for r in controls if r['split'] == args.split], start))
    print(json.dumps(dict(split=args.split, cpu_seconds=time.process_time() - start,
                          acoustics=acoustics.configuration()), sort_keys=True))


if __name__ == '__main__':
    main()
