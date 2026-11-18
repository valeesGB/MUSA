"""Render the RM-004 protocol's procedural controls as exact PCM16 WAV."""
from hashlib import sha256
from io import BytesIO
from itertools import combinations, product
import json
from pathlib import Path
import wave

import numpy as np

ROLES = ('bass', 'drums', 'keys', 'lead')
TIMBRES = ('electric bass', 'synthesized bass', 'acoustic drum kit', 'electronic drum kit',
           'piano', 'synthesizer pad', 'electric guitar', 'monophonic synthesizer')
WEIGHTS = ((1,.45,.18), (1,.12,.65), (1,.62,.21), (1,.23,.72),
           (1,.53,.31), (1,.31,.11), (1,.71,.39), (1,.25,.55))
EDGES = ('silence', 'quiet', 'sustained', 'noise', 'dc', 'clipping', 'cancellation',
         'ramp', 'swing', 'sparse', 'ambiguous', 'boundary-step')
SHARED = {'silence', 'sustained', 'dc', 'boundary-step'}


def wav(audio, rate):
    pcm = np.clip(np.rint(audio * 32768), -32768, 32767).astype('<i2')
    target = BytesIO()
    with wave.open(target, 'wb') as writer:
        writer.setparams((1 if pcm.ndim == 1 else pcm.shape[1], 2, rate, 0, 'NONE', ''))
        writer.writeframes(pcm.tobytes())
    return target.getvalue()


def insert(audio, signal, seconds, rate):
    start = round(seconds * rate)
    size = min(len(audio) - start, len(signal))
    if size > 0:
        audio[start:start + size] += signal[:size]
    return start


def rhythmic(family, bpm, seconds, rate, edge=None):
    audio = np.zeros(seconds * rate)
    meter = 4 if family == 'A' else 3
    t = np.arange(round(rate * (.02 if family == 'A' else .03))) / rate
    pulse = (np.sin(2 * np.pi * 1000 * t) * np.exp(-t / .004) if family == 'A' else
             np.sin(2 * np.pi * 700 * t) * np.minimum(t / .005, (.03 - t) / .025))
    schedule = []
    i, at = 0, .1
    while round(at * rate) < len(audio):
        period = 60 / (80 + 5*i if edge == 'ramp' else bpm)
        amp = .65 if i % meter == 0 else .4
        if edge != 'sparse' or i % 2 == 0:
            amp *= .5 if edge == 'ambiguous' and i % 2 else 1
            frame = insert(audio, pulse * amp, at, rate)
            schedule.append(dict(kind='beat', index=i, time=at, frame=frame, amplitude=amp))
            if edge == 'swing' or (family == 'B' and edge not in ('sparse', 'ambiguous')):
                offbeat = at + period * 2/3
                gain = amp * (.5 if edge == 'swing' else .25)
                if round(offbeat * rate) < len(audio):
                    frame = insert(audio, pulse * gain, offbeat, rate)
                    schedule.append(dict(kind='subdivision', index=i, time=offbeat, frame=frame, amplitude=gain))
        i += 1
        at = at + period if edge == 'ramp' else .1 + i * period
    return audio, schedule


def edge_audio(family, case):
    rate, seconds = 22050, 8
    shape = rate * seconds
    t = np.arange(shape) / rate
    seed = 4101 if family == 'A' else 4102
    if case == 'silence':
        return np.zeros(shape), []
    if case == 'sustained':
        return .25 * np.sin(2 * np.pi * 220 * t), []
    if case == 'dc':
        return np.full(shape, .125), []
    if case == 'boundary-step':
        return np.where(t < 4, .125, -.125), []
    if case == 'noise':
        return np.random.Generator(np.random.PCG64(seed)).uniform(-.1, .1, size=shape), []
    audio, schedule = rhythmic(family, 110, seconds, rate, case)
    if case == 'quiet':
        audio /= 1024
    if case == 'clipping':
        audio *= 8
    if case == 'cancellation':
        audio = np.column_stack((audio, -audio))
    return audio, schedule


def instrument(bank, code, bpm, seconds):
    rate = 48000
    period = 60 / bpm
    a = bank == 'A'
    beats, roots = ((0,1,2,3), (48,53,55,50)) if a else ((0,.75,2.5), (51,46,56))
    role = code // 2
    attack = .005 if a else .015
    length = (.09 if a else .13) if role == 1 else period * (.5 if a else .75)
    t = np.arange(round(rate * length)) / rate
    up = t / attack if a else (1 - np.cos(np.pi * t / attack)) / 2
    decay = np.maximum(0, (length - t) / (length - attack))
    envelope = np.where(t < attack, up, decay if a else decay ** 2)
    audio, schedule = np.zeros(seconds * rate), []
    for bar in range(int(seconds / (4 * period)) + 1):
        for index, (offset, root) in enumerate(zip(beats, roots)):
            at = .1 + (bar * 4 + offset) * period
            if round(at * rate) >= len(audio):
                break
            pitches = ((root - 12,), (), (root, root + 4, root + 7), (root + 12,))[role]
            freqs = [440 * 2 ** ((p-69)/12) for p in pitches] if pitches else [
                (65,180,300,180)[(bar * len(beats) + index) % 4]]
            weights = WEIGHTS[code]
            harmonics = [sum(w * np.sin(2*np.pi*f*n*t) for n,w in enumerate(weights, 1))
                         for f in freqs]
            signal = np.mean(harmonics, axis=0) / sum(weights) * .3 * envelope
            frame = insert(audio, signal, at, rate)
            schedule.append(dict(time=at, frame=frame, pitches=pitches, frequencies=freqs))
    return audio, schedule


def render(root):
    root.mkdir(parents=True, exist_ok=False)
    records, stem_bytes, shared = [], {}, {}

    def save(identity, kind, family, audio, rate, schedule, group, **recipe):
        split = {'A': 'development', 'B': 'held_out', 'shared': 'shared'}[family]
        raw = wav(audio, rate)
        path = identity + '.wav'
        (root / path).write_bytes(raw)
        row = dict(id=identity, kind=kind, family=family, split=split, path=path,
                   audio_sha256=sha256(raw).hexdigest(), group=group, composition=group,
                   format=dict(rate=rate, frames=len(audio), channels=1 if audio.ndim == 1 else audio.shape[1]),
                   events=schedule, recipe=recipe,
                   references=dict(duration='exact generated frame count and sample rate', bpm=recipe.get('bpm'),
                                   role=recipe.get('role'), timbre=recipe.get('timbre')))
        records.append(row)
        return row, raw

    for family in ('A', 'B'):
        for bpm, seconds, rate in product((73,80,97,110,127,140), (4,6,8,10), (22050,48000)):
            audio, schedule = rhythmic(family, bpm, seconds, rate)
            save(f'timing-{family}-{bpm}-{seconds}-{rate}', 'timing', family, audio, rate,
                 schedule, f'timing-{family}-{bpm}', bpm=bpm, seconds=seconds, meter=4 if family == 'A' else 3)
        for case in EDGES:
            audio, schedule = edge_audio(family, case)
            identity = f'edge-{family}-{case}'
            bpm = 110 if case in ('quiet', 'clipping', 'swing') else None
            if case in SHARED:
                raw = wav(audio, 22050)
                if case in shared:
                    existing, source = shared[case]
                    if raw != source:
                        raise ValueError(f'shared control mismatch: {case}')
                    existing['aliases'].append(identity)
                else:
                    shared[case] = save(f'edge-shared-{case}', 'edge', 'shared', audio, 22050,
                                        schedule, f'edge-shared-{case}', case=case)
                    shared[case][0]['aliases'] = [identity]
                continue
            save(identity, 'edge', family, audio, 22050, schedule, identity, case=case, bpm=bpm,
                 seed=(4101 if family == 'A' else 4102) if case == 'noise' else None)
        for code, bpm, seconds in product(range(8), (80,110,140), (6,10)):
            audio, schedule = instrument(family, code, bpm, seconds)
            row, raw = save(f'instrument-{family}-{code}-{bpm}-{seconds}', 'instrument', family,
                            audio, 48000, schedule, f'instrument-{family}-{code}', nominal_bpm=bpm,
                            seconds=seconds, template_code=code, role=ROLES[code//2], timbre=TIMBRES[code])
            if bpm == 110 and seconds == 10 and code % 2 == 0:
                stem_bytes[family, code//2] = (row, raw)
        for first, second in combinations(range(4), 2):
            stems = [stem_bytes[family, role] for role in (first, second)]
            channels = []
            for _, raw in stems:
                with wave.open(BytesIO(raw)) as handle:
                    channels.append(np.frombuffer(handle.readframes(handle.getnframes()), dtype='<i2') / 32768)
            group = f'mixture-{family}-{first}-{second}'
            for index, gains in enumerate(((.5,.5),(.75,.25))):
                audio = channels[0]*gains[0] + channels[1]*gains[1]
                save(f'{group}-{index}', 'mixture', family, audio, 48000, [], group,
                     stems=[dict(id=r['id'], audio_sha256=r['audio_sha256'], gain=gain,
                                 role=r['recipe']['role'], timbre=r['recipe']['timbre'])
                            for (r, _), gain in zip(stems, gains)])
    if len(records) != 236:
        raise ValueError('incomplete control schedule')
    seen = {}
    for row in records:
        if row['split'] == 'shared' and len(row['aliases']) != 2:
            raise ValueError('incomplete shared aliases')
        for key in ('audio_sha256', 'composition', 'family'):
            identity = (key, row[key])
            if seen.setdefault(identity, row['split']) != row['split']:
                raise ValueError(f'cross-split {key}: {row["id"]}')
    return sorted(records, key=lambda r: r['id'])


def write_rows(path, rows):
    with path.open('w', encoding='utf-8') as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + '\n')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    records = render(args.output)
    write_rows(args.output / 'controls.jsonl', records)
