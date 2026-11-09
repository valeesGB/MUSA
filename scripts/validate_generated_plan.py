#!/usr/bin/env python3
"""Check the TASK-028 frozen attempt inventory without running generation."""
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path


def validate(path):
    plan = json.loads(path.read_text())
    if set(plan) != {'schema_version', 'state', 'protocol', 'generator', 'annotation_resources', 'attempts'}:
        raise ValueError('unexpected plan fields')
    if plan['schema_version'] != 'musa-generated-attempt-plan-1' or plan['state'] != 'frozen':
        raise ValueError('unknown plan schema/state')
    if plan['generator'] is not None or plan['annotation_resources'] != 'deferred_unconfirmed':
        raise ValueError('resource decisions require protocol revision')
    if plan['protocol'] != 'docs/evaluation/generated-audio-protocol-v1.md':
        raise ValueError('unexpected protocol reference')
    roles = {'bass': ('electric bass', 'synthesized bass'),
             'drums': ('acoustic drum kit', 'electronic drum kit'),
             'keys': ('piano', 'synthesizer pad'),
             'lead': ('electric guitar', 'monophonic synthesizer')}
    expected = []
    for role, timbres in roles.items():
        for tempo, condition, seed in itertools.product((80, 110, 140), ('A', 'B'), (42, 43)):
            expected.append(dict(attempt_id=f'planned-{len(expected)+1:03d}',
                family_id=f'{role}-{tempo}-{condition}', requested_role=role,
                requested_bpm=tempo, timbre_condition=condition,
                requested_timbre=timbres[condition == 'B'], seed=seed, requested_duration_seconds=10))
    # Exact finite JSON types and canonical ordering; bools must not stand in for numbers.
    canonical = lambda value: json.dumps(value, sort_keys=True, allow_nan=False)
    if canonical(plan['attempts']) != canonical(expected):
        raise ValueError('attempt inventory differs from declared factorial plan')
    receipt = json.loads(path.with_name('freeze.json').read_text())
    protocol = Path(__file__).resolve().parents[1]/plan['protocol']
    actual = dict(schema_version='musa-generated-protocol-freeze-1',
                  plan_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  protocol_sha256=hashlib.sha256(protocol.read_bytes()).hexdigest())
    if receipt != actual:
        raise ValueError('protocol/plan freeze receipt mismatch')
    return dict(state=plan['state'], attempts=len(expected),
                per_role=dict(Counter(r['requested_role'] for r in expected)),
                families=len({r['family_id'] for r in expected}),
                requested_audio_seconds=sum(r['requested_duration_seconds'] for r in expected),
                plan_sha256=actual['plan_sha256'], protocol_sha256=actual['protocol_sha256'])


if __name__ == '__main__':
    print(json.dumps(validate(Path(__file__).resolve().parents[1]/'benchmarks/generated-v1/attempt-plan.json'), indent=2))
