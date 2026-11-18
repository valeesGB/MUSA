"""Measure frozen CLAP construction-tag rankings and paired robustness."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import time

import numpy as np
import soundfile as sf

from musa.retrieval import clap
from musa.screening.roles import DESCRIPTIONS
from scripts.automatic_controls_v1 import ROLES, wav, write_rows
from scripts.automatic_timing_v1 import observe

CONFIG = Path('benchmarks/generated-v1/timbre-scoring-v1.json')
BUDGET = 900


def text_sets():
    frozen = json.loads(CONFIG.read_bytes())
    descriptions = frozen['descriptions']
    timbres = {key: text for role in ROLES for key, text in descriptions[role].items()}
    roles = dict(zip(ROLES, DESCRIPTIONS))
    sets = {
        'role': roles,
        'role-expanded': dict(roles, vocal='A sung vocal loop.', field='A field recording.'),
        'role-paraphrase': dict(zip(ROLES, (
            'A repeating bass part.', 'A repeating percussion part.',
            'A repeating keyboard part.', 'A repeating lead melody.'))),
        'timbre': timbres,
        'timbre-expanded': dict(timbres, violin='An audio loop played on bowed violin.',
                                 trumpet='An audio loop played on trumpet.'),
        'timbre-paraphrase': {key: f'A repeating passage played on {key}.' for key in timbres},
    }
    for role in ROLES:
        sets[f'timbre-within-{role}'] = descriptions[role]
        sets[f'timbre-within-paraphrase-{role}'] = {
            key: sets['timbre-paraphrase'][key] for key in descriptions[role]}
    if frozen['encoder'] != clap.settings() or frozen['device'] != 'cpu':
        raise ValueError('encoder configuration mismatch')
    return sets, frozen


def scores(labels, values, targets):
    alternatives = dict(zip(labels, map(float, values)))
    maximum = max(alternatives.values())
    top = sorted(k for k, score in alternatives.items() if score == maximum)
    rankings = {}
    for target in targets:
        value = alternatives[target]
        competitors = [score for k, score in alternatives.items() if k != target]
        rankings[target] = dict(rank=1 + sum(score > value for score in competitors),
                                margin=value - max(competitors), in_top=target in top,
                                unique_top=top == [target])
    return dict(scores=alternatives, top=top, rankings=rankings)


def schedule(controls, sets):
    for control in controls:
        recipe = control['recipe']
        kind = control['kind']
        if kind not in ('instrument', 'mixture') and recipe.get('case') not in (
                'silence', 'sustained', 'cancellation'):
            continue
        by_role, by_timbre = [], []
        if kind == 'instrument':
            by_role, by_timbre = [recipe['role']], [recipe['timbre']]
        elif kind == 'mixture':
            by_role = [stem['role'] for stem in recipe['stems']]
            by_timbre = [stem['timbre'] for stem in recipe['stems']]
        eligible_sets = {}
        for key, labels in sets.items():
            if key.startswith('timbre-within') and not any(t in labels for t in by_timbre):
                continue
            targets = by_role if key.startswith('role') else by_timbre
            eligible_sets[key] = [target for target in targets if target in labels]
        yield control, eligible_sets


def collect(root, controls, checkpoint, start, limit):
    sets, frozen = text_sets()
    initialization_error = None
    encoder = None
    matrices = {}
    try:
        if limit <= 0:
            raise ValueError('CLAP CPU allocation exhausted.')
        encoder = clap.ClapEncoder(checkpoint)
        phrases = list(dict.fromkeys(text for labels in sets.values() for text in labels.values()))
        lookup = dict(zip(phrases, encoder.text(phrases).astype(np.float64)))
        matrices = {key: np.stack([lookup[text] for text in labels.values()]) for key, labels in sets.items()}
    except (OSError, ImportError, RuntimeError, ValueError) as error:
        initialization_error = f'{type(error).__name__}: {error}'

    for row, eligible in schedule(controls, sets):
        raw = (root / row['path']).read_bytes()
        if sha256(raw).hexdigest() != row['audio_sha256']:
            raise ValueError(f"control digest mismatch: {row['id']}")
        audio, rate = sf.read(BytesIO(raw), dtype='float64', always_2d=True)
        variants = ['original', 'gain-half', 'reversed'] if row['kind'] == 'instrument' else ['original']
        for variant in variants:
            source = raw
            if variant == 'gain-half':
                source = wav(audio * .5, rate)
            elif variant == 'reversed':
                source = wav(audio[::-1], rate)
            observed = sha256(source).hexdigest()
            vector = None
            reason = initialization_error
            if reason is None:
                if time.process_time() - start >= limit:
                    reason = 'CLAP CPU allocation exhausted.'
                else:
                    try:
                        pcm, rate = sf.read(BytesIO(source), dtype='float32', always_2d=True)
                        vector = encoder.audio(clap.prepare_waveform(pcm, rate))[0].astype(np.float64)
                    except (OSError, RuntimeError, ValueError) as error:
                        reason = f'{type(error).__name__}: {error}'
            for key, targets in eligible.items():
                values = scores(sets[key], matrices[key] @ vector, targets) if vector is not None else None
                method = dict(encoder=frozen['encoder'], descriptions=sets[key],
                              tokenizer_fingerprint=encoder.tokenizer_fingerprint if encoder else None,
                              scoring=frozen['scoring'])
                field = 'role' if key.startswith('role') else 'timbre'
                basis = {'instrument': 'procedural construction tag',
                         'mixture': 'both construction tags, no single correct class'}.get(
                             row['kind'], 'unsupported-input probe')
                record = observe(row, field, method, variant, observed, targets or None, basis, values, reason)
                record['text_set'] = key
                record['classifier_abstained'] = True
                record['validation_receipts'] = None
                yield record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls', type=Path)
    parser.add_argument('checkpoint', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--split', choices=('development', 'held_out', 'shared'), required=True)
    parser.add_argument('--cpu-seconds', type=float, required=True)
    args = parser.parse_args()
    start = time.process_time()
    controls = [json.loads(line) for line in (args.controls/'controls.jsonl').read_text().splitlines()]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8'):
        pass
    rows = collect(args.controls, [r for r in controls if r['split'] == args.split],
                   args.checkpoint, start, min(args.cpu_seconds, BUDGET))
    write_rows(args.output, rows)
    print(json.dumps(dict(split=args.split, cpu_seconds=time.process_time() - start), sort_keys=True))


if __name__ == '__main__':
    main()
