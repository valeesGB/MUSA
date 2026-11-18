"""Measure frozen technical diagnostics over verified generated audio."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import struct
import sys
import time
import subprocess

import numpy as np
import soundfile as sf

from scripts.automatic_timing_v1 import observe
from scripts.release_generated import verify

ROOT = Path(__file__).resolve().parents[1]
RELEASE_CHECKSUMS = '6b3ae1b2d334f39aca89f25e5fe9c878f3de88efcc555f8810ed86ffdef587ec'
UNSUPPORTED = {
    'vocals': 'No validated detector or independent vocal reference in scope.',
    'isolated_part': 'Constructed stem counts provide no reference for generated source isolation.',
    'audible_artifacts': 'Waveform flags do not establish the cause or audibility of an artifact.',
    'musical_usability': 'No independent musical-quality reference in scope.',
    'perceptual_loop_quality': 'Boundary and estimated beat alignment are waveform diagnostics.',
}


def digest(raw):
    return sha256(raw).hexdigest()


def riff_format(raw):
    """Read frame counts independently of libsndfile, including WAVE extensible."""
    if len(raw) < 12 or raw[:4] != b'RIFF' or raw[8:12] != b'WAVE':
        raise ValueError('expected little-endian RIFF WAVE')
    if struct.unpack_from('<I', raw, 4)[0] + 8 != len(raw):
        raise ValueError('RIFF size mismatch')
    chunks = {}
    offset = 12
    while offset < len(raw):
        if offset + 8 > len(raw):
            raise ValueError('incomplete chunk header')
        name, size = struct.unpack_from('<4sI', raw, offset)
        start = offset + 8
        offset = start + size + (size % 2)
        if offset > len(raw):
            raise ValueError('incomplete RIFF chunk or padding')
        if name in (b'fmt ', b'data'):
            if name in chunks:
                raise ValueError('duplicate fmt or data chunk')
            chunks[name] = (start, size)
    if chunks.keys() != {b'fmt ', b'data'}:
        raise ValueError('missing fmt or data chunk')
    start, size = chunks[b'fmt ']
    if size < 16:
        raise ValueError('incomplete format chunk')
    code, channels, rate, byte_rate, align, bits = struct.unpack_from('<HHIIHH', raw, start)
    if code == 0xfffe:
        if size < 40:
            raise ValueError('incomplete extensible format')
        extension, valid_bits = struct.unpack_from('<HH', raw, start + 16)
        guid = raw[start + 24:start + 40]
        if extension < 22 or extension + 18 > size or valid_bits != bits:
            raise ValueError('invalid extensible format')
        if guid[4:] != bytes.fromhex('00001000800000aa00389b71'):
            raise ValueError('unknown extensible format GUID')
        code = int.from_bytes(guid[:4], 'little')
    if (code, bits) not in ((1, 16), (3, 32)):
        raise ValueError('expected PCM16 or IEEE float32')
    if not channels or not rate or align != channels * (bits // 8) or byte_rate != rate * align:
        raise ValueError('invalid format dimensions or byte rate')
    size = chunks[b'data'][1]
    if size % align or not size:
        raise ValueError('expected nonempty complete frames')
    return dict(rate=rate, channels=channels, frames=size // align, encoding={1: 'PCM16', 3: 'FLOAT'}[code])


def measure(raw, bpm):
    info = riff_format(raw)
    audio, rate = sf.read(BytesIO(raw), dtype='float64', always_2d=True)
    frames, channels = audio.shape
    if (frames, channels, rate) != (info['frames'], info['channels'], info['rate']):
        raise ValueError('RIFF and decoder disagree')
    if not np.isfinite(audio).all():
        raise ValueError('nonfinite decoded samples')
    rms = np.sqrt(np.mean(audio ** 2, axis=0))
    pcm = info['encoding'] == 'PCM16'
    endpoint = (audio == -1) | (audio == 32767 / 32768)
    excursion = np.abs(audio) >= 1
    all_zero = not np.any(audio)
    peak_rms = float(rms.max())
    mono_rms = float(np.sqrt(np.mean(audio.mean(axis=1) ** 2)))
    jump = np.abs(audio[0] - audio[-1])
    percentile = (np.quantile(np.abs(np.diff(audio, axis=0)), .95, axis=0)
                  if frames > 1 else None)
    beats = frames / rate * bpm / 60 if bpm is not None and math.isfinite(bpm) and bpm > 0 else None
    return dict(
        format=info, finite_pcm=True, duration_seconds=frames / rate, rms=rms.tolist(),
        absolute_dc=np.abs(audio.mean(axis=0)).tolist(),
        endpoint_fraction=endpoint.mean(axis=0).tolist() if pcm else None,
        full_scale_fraction=excursion.mean(axis=0).tolist() if not pcm else None,
        all_zero=all_zero, quiet=not all_zero and peak_rms <= .001,
        saturation=bool(np.any(endpoint if pcm else excursion)),
        potential_cancellation=channels == 2 and peak_rms > 0 and mono_rms <= .01 * peak_rms,
        mono_rms=mono_rms, endpoint_jumps=jump.tolist(), maximum_endpoint_jump=float(jump.max()),
        adjacent_difference_p95=percentile.tolist() if percentile is not None else None,
        boundary_flag=bool(np.any(jump > percentile)) if percentile is not None else None,
        beat_distance=abs(beats - round(beats)) if beats is not None else None,
    )


def load_generated(release):
    report = json.loads((release / 'report.json').read_bytes())
    saved = {row['sample_id']: row for row in report['attempts']}
    labels = sorted(json.loads((release / 'prompt-labels.json').read_bytes()),
                    key=lambda row: row['sample_id'])
    if len(labels) != 192 or len(saved) != 192 or set(saved) != {r['sample_id'] for r in labels}:
        raise ValueError('expected 192 unique, joined generated attempt IDs')
    for row in labels:
        evidence = saved[row['sample_id']]
        if (row['audio_sha256'], row['audio_path'], row['labels']) != (
                evidence['audio_sha256'], evidence['audio_path'], evidence['labels']):
            raise ValueError(f"generated evidence mismatch for {row['sample_id']}")
        bpm = evidence['coherence']['bpm']
        estimate = bpm['comparisons'][0]['direct']['observed'] if bpm['status'] == 'available' else None
        yield row, evidence['source_bundle'], estimate


def collect(release):
    method = digest(Path(__file__).read_bytes())
    for row, source, estimate in load_generated(release):
        observed = None
        reference = row['audio_sha256']
        try:
            raw = (release / row['audio_path']).read_bytes()
            observed = digest(raw)
            if observed != reference:
                raise ValueError('audio digest mismatch')
            values = measure(raw, estimate)
            state, reason = 'available', None
        except (OSError, TypeError, ValueError, sf.LibsndfileError) as error:
            values = None
            state, reason = ('conflicting' if observed and observed != reference else 'unavailable'), str(error)
        condition = {key: row['labels'][key] for key in ('role', 'timbre', 'bpm')}
        metadata = dict(
            run_id='automatic-technical-v1', id=row['sample_id'], attempt_id=row['attempt_id'],
            original_audio_sha256=reference, observed_audio_sha256=observed,
            split='generated', group=[condition[key] for key in ('role', 'timbre', 'bpm')],
            condition=dict(**condition, collection=source, template=row['prompt_template'], seed=row['seed']),
            method_sha256=method, variant='original', text_set=None,
        )
        yield dict(**metadata, field='technical', state=state, reason=reason,
                   reference_basis='RIFF structure and decoded PCM; saved BPM for beat distance',
                   reference_value=None, observations=values)
        for field, explanation in UNSUPPORTED.items():
            yield dict(**metadata, field=field, state='unsupported', reason=explanation,
                       reference_basis=None, reference_value=None, observations=None)
        yield dict(**metadata, field='key', state='not_requested', reason='Key was not requested.',
                   reference_basis=None, reference_value=None, observations=None)


def collect_controls(root, timing_dir):
    controls = [json.loads(line) for line in (root / 'controls.jsonl').read_text().splitlines()]
    estimates = {}
    for path in sorted(timing_dir.glob('timing-*.jsonl')):
        for line in path.read_text().splitlines():
            row = json.loads(line)
            if row['field'] == 'tempo' and row['variant'] == 'original' and row['state'] == 'available':
                estimates[row['id'], row['observed_audio_sha256']] = row['observations']['estimated_bpm']
    method = dict(revision=digest(Path(__file__).read_bytes()), libsndfile=sf.__libsndfile_version__)
    for row in controls:
        recipe = row['recipe']
        if row['kind'] != 'edge' and not (row['kind'] == 'timing' and recipe['bpm'] == 110
                                         and recipe['seconds'] == 8 and row['format']['rate'] == 22050):
            continue
        observed, values, reason = None, None, None
        try:
            raw = (root / row['path']).read_bytes()
            observed = digest(raw)
            if observed != row['audio_sha256']:
                raise ValueError('control digest mismatch')
            estimate = estimates.get((row['id'], observed)) if recipe.get('bpm') is not None else None
            values = measure(raw, estimate)
        except (OSError, ValueError, sf.LibsndfileError) as error:
            reason = str(error)
        yield observe(row, 'technical', method, 'original', observed,
                      recipe.get('case', 'clean'), 'procedural construction', values, reason)


def summarize(rows):
    strata = defaultdict(list)
    for row in rows:
        strata[row['field'], row['split'], 'all', 'all'].append(row)
        for key, value in row['condition'].items():
            strata[row['field'], row['split'], key, str(value)].append(row)
    result = []
    for (field, split, axis, value), members in sorted(strata.items()):
        available = [r['observations'] for r in members if r['state'] == 'available']
        flags = {flag: sum(row[flag] is True for row in available)
                 for flag in ('all_zero', 'quiet', 'saturation', 'potential_cancellation', 'boundary_flag')}
        result.append(dict(
            field=field, scope=split, stratum={axis: value}, planned=len(members),
            eligible=len(members) if field == 'technical' else 0, available=len(available),
            groups=len({json_text(r['group']) for r in members}),
            states=dict(Counter(r['state'] for r in members)),
            reasons=dict(Counter(r['reason'] for r in members if r['reason'])),
            metrics=flags if field == 'technical' else {},
            interval=dict(reason='Fixed generated cohort.' if split == 'generated' else
                          'Individual fixture outcomes are retained in observations.'),
            disposition=('limited' if available else 'inconclusive') if field == 'technical'
            else ('not_requested' if field == 'key' else 'unsupported'),
        ))
    return result


def json_text(value):
    return json.dumps(value, sort_keys=True, allow_nan=False) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--controls', type=Path, required=True)
    parser.add_argument('--timing-dir', type=Path, required=True)
    args = parser.parse_args()
    start = time.process_time()
    elapsed = time.monotonic()
    release, output = args.release.resolve(), args.output.resolve()
    if any(path.is_relative_to(root) for path, root in ((output, release), (release, output))):
        parser.error('output and release must be disjoint')
    subprocess.run(['sha256sum', '-c', 'benchmarks/generated-v1/automatic-evaluation-v1.sha256'],
                   cwd=ROOT, check=True)
    if digest((release / 'checksums.json').read_bytes()) != RELEASE_CHECKSUMS:
        raise ValueError('release checksum manifest mismatch')
    verification = verify(release)
    rows = sorted([*collect(release), *collect_controls(args.controls, args.timing_dir)],
                  key=lambda row: (row['id'], row['field']))
    if digest((release / 'checksums.json').read_bytes()) != RELEASE_CHECKSUMS:
        raise ValueError('release checksum manifest changed')

    output.mkdir(parents=True, exist_ok=False)
    (output / 'observations.jsonl').write_text(''.join(map(json_text, rows)), encoding='utf-8')
    (output / 'summary.json').write_text(json_text(summarize(rows)), encoding='utf-8')
    (output / 'stage.json').write_text(json_text(dict(
        command=sys.argv, release_verification=verification, release_checksums=RELEASE_CHECKSUMS,
        cpu_seconds=time.process_time()-start, elapsed_seconds=time.monotonic()-elapsed,
        numpy=np.__version__, libsndfile=sf.__libsndfile_version__,
    )), encoding='utf-8')
    checksums = ''.join(f'{digest(path.read_bytes())}  {path.name}\n' for path in sorted(output.iterdir()))
    (output / 'checksums.sha256').write_text(checksums, encoding='utf-8')


if __name__ == '__main__':
    main()
