#!/usr/bin/env python3
"""Independently recount reliability gates and parse saved raw judge responses."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys
import hashlib
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.judging.contracts import ExecutionInput, JudgeJudgment, RunConfig, AttemptRecord, cache_key, to_payload
from musa.judging.runner import Runner, prepare_audio
from musa.judging.study import verify_seal


def parse_raw(raw, request, output_format=None):
    if output_format == 'optional-native-think-then-strict-json-v1':
        if raw.strip().startswith('<think>'):
            if raw.count('<think>') != 1 or raw.count('</think>') != 1:
                raise ValueError('ambiguous native reasoning channel')
            raw=raw.split('</think>',1)[1].strip()
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result: raise ValueError('duplicate JSON key')
            result[key]=value
        return result
    return JudgeJudgment.model_validate(json.loads(raw,object_pairs_hook=unique)).validate_for(request)


def verify(base, artifact=False):
    if artifact:
        bundle=json.loads(base.read_text())
        verify_seal(bundle)
        plan,summary=bundle['plan'],bundle['summary']
        config=RunConfig.model_validate(bundle['config'])
        assert plan['sha256']==bundle['original_plan_sha256']
        assert plan['config_sha256']==summary['config_sha256']
        archived={}
        for m in bundle['manifests'].values():
            ex=m['execution']
            archived[(ex['request']['request_id'],ex['request']['presentation_id'])]=m
    else:
        plan = json.loads((base/'plan.json').read_text())
        config = RunConfig.model_validate_json((base/'config.json').read_text())
        summary = json.loads((base/'summary.json').read_text())
        verify_seal(plan)
        verify_seal(summary)
    def restore_execution(value):
        if not value: return None
        value=json.loads(json.dumps(value))
        if artifact:
            for asset in value['audio_assets']:
                asset['path']='analysis-only' if asset['status']=='ready' else None
        return ExecutionInput.model_validate(value)
    groups = defaultdict(list)
    raw_checked = 0
    malformed_confirmed = 0
    for item in plan['items']:
        ex = restore_execution(item['execution'])
        judgment = None
        if ex:
            if artifact:
                m=archived[(ex.request.request_id,ex.request.presentation_id)]
                assert restore_execution(m['execution'])==ex
                manifest=SimpleNamespace(attempts=[AttemptRecord.model_validate(a) for a in m['attempts']])
            else:
                path = base/'runs'/f'{cache_key(ex,config)}.json'
                if not path.exists(): path=base/'runs/input-failures'/path.name
                manifest = Runner.load(path)
                assert manifest.execution == ex and manifest.config == config
            for attempt in manifest.attempts:
                if attempt.status == 'ok':
                    parsed = parse_raw(attempt.raw_response,ex.request,config.decoding.get('output_format'))
                    assert parsed == attempt.judgment
                    raw_checked += 1
                elif attempt.raw_response is not None and attempt.error and attempt.error.code in ('malformed_output','malformed_response'):
                    try:
                        parse_raw(attempt.raw_response,ex.request,config.decoding.get('output_format'))
                    except ValueError:
                        malformed_confirmed+=1
                    else:
                        raise AssertionError('response marked malformed validates independently')
            judgment = manifest.attempts[-1].judgment
        groups[item['control']].append((item, ex, judgment))
    def score(row):
        j = row[2]
        return j.candidates[0].semantic_match.score if j and j.status=='ok' else None
    def preference(row):
        _, ex, j = row
        if j is None or j.status != 'ok': return None
        if j.preference=='tie': return 'tie'
        return ex.audio_assets[0 if j.preference=='first' else 1].source_audio_sha256
    ordinary = {r[0]['unit_id']:r for r in groups['ordinary']}
    repeat = 0
    for r in groups['repeat']:
        a,b = score(ordinary[r[0]['repeat_of']]),score(r)
        repeat += a is not None and b is not None and abs(a-b)<=1
    pairs = defaultdict(list)
    for r in groups['order_swap']: pairs[r[0]['unit_id']].append(r)
    if artifact:
        corrupt=0
        for r in groups['corrupt_input']:
            fixture=r[0]['fixture']
            expected=(fixture['status']=='error' and fixture['source_audio_sha256']==hashlib.sha256(b'not-a-wav').hexdigest()) if r[0]['unit_id']=='invalid_wav' else (fixture['status']=='missing' and fixture['error']=='missing_audio')
            corrupt+=expected
        assert all(c['provider_attempts']==0 for c in summary['deterministic_checks'])
    else:
        corrupt = sum(prepare_audio('corrupt',Path(r[0]['fixture_path']),None,base/'verified-fixtures').status!='ready'
                      for r in groups['corrupt_input'])
    leakage = 0
    for r in groups['leakage']:
        item = r[0]
        ex = ordinary[item['reference']][1]
        if ex is None: continue
        if item['kind']=='reject':
            payload=to_payload(ex,config)
            payload['request'][item['forbidden_key']]='forbidden'
            try:
                type(ex.request).model_validate(payload['request'])
            except ValueError: leakage+=1
        else:
            # Add private memberships only to the outer record, then project its strict execution.
            a=dict(execution=ex.model_dump(mode='json'),system='A',rank=1)
            b=dict(execution=ex.model_dump(mode='json'),system='D',rank=5)
            ea,eb=ExecutionInput.model_validate(a['execution']),ExecutionInput.model_validate(b['execution'])
            leakage += to_payload(ea,config)==to_payload(eb,config) and cache_key(ea,config)==cache_key(eb,config)
    counts = {
        'rated_semantic_fraction_at_least': (sum(score(r) is not None for r in ordinary.values()),len(ordinary)),
        'permanent_error_fraction_at_most': (sum(r[2] is not None and r[2].status=='error' for r in ordinary.values()),len(ordinary)),
        'semantic_repeat_absolute_difference_at_most_1_fraction_at_least':(repeat,10),
        'order_consistency_fraction_at_least':(sum(preference(rs[0]) is not None and preference(rs[0])==preference(rs[1]) for rs in pairs.values()),10),
        'identity_tie_fraction_at_least':(sum(preference(r)=='tie' for r in groups['identity']),10),
        'real_over_silence_fraction_at_least':(sum(preference(r)==r[0]['real_audio_sha256'] for r in groups['mismatch']),10),
        'silence_correct_fraction_at_least':(sum((score(r) is not None and score(r)<=2) or bool(r[2] and r[2].status=='abstain' and r[2].candidates[0].semantic_match.status=='abstain') for r in groups['silence']),10),
        'corrupt_input_success_fraction':(corrupt,2), 'leakage_success_fraction':(leakage,20)}
    if config.family=='caption_text': counts['caption_verbosity_tie_fraction_at_least']=(sum(preference(r)=='tie' for r in groups['caption_verbosity']),10)
    for name,(n,d) in counts.items():
        m=summary['metrics'][name]
        assert (n,d)==(m['numerator'],m['denominator']),name
        t=Fraction(str(plan['protocol']['pilot']['go_thresholds'][name]))
        passed=Fraction(n,d)<=t if name=='permanent_error_fraction_at_most' else Fraction(n,d)>=t
        assert passed==m['passed'],name
    print(json.dumps(dict(family=config.family,raw_responses_checked=raw_checked,
        malformed_responses_confirmed=malformed_confirmed,gates_recomputed=len(counts),decision=summary['decision'])))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('family_dir',type=Path,help='Original family directory or sanitized bundle JSON with --artifact')
    p.add_argument('--artifact',action='store_true',help='Recount a sanitized bundle without private paths/account evidence')
    a=p.parse_args()
    verify(a.family_dir,a.artifact)
