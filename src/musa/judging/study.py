"""Deterministic frozen pilot controls and evidence-bound reliability decisions."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import wave

from .contracts import (ExecutionInput, JudgeRequest, RunConfig, cache_key, digest,
                        text_sha256, to_payload)
from .protocol import load_protocol, selection_digest, sha256_file
from .runner import Runner, prepare_audio


def sealed(value):
    return dict(value, sha256=digest(value))


def verify_seal(value):
    if value.get('sha256') != digest({k: v for k, v in value.items() if k != 'sha256'}):
        raise ValueError('evidence integrity mismatch')


def captioner_signature(provenance):
    keys = ('generation_model_id', 'generation_model_revision', 'generation_prompt_sha256',
            'preprocessing', 'decoding', 'environment', 'seed')
    return digest({k: provenance[k] for k in keys})


def audit_pool(directory):
    directory = Path(directory)
    manifest = json.loads((directory / 'manifest.json').read_text())
    for name, expected in {**manifest['artifacts'], **manifest['audio']}.items():
        path = (directory / name).resolve()
        if not path.is_relative_to(directory.resolve()) or sha256_file(path) != expected:
            raise ValueError('pool artifact hash mismatch')
    return json.loads((directory / 'pool.json').read_text())


def prepare_pilot(pool_dir: Path, protocol_dir: Path, config: RunConfig,
                  output: Path, captions=None):
    protocol = load_protocol(protocol_dir)
    if config.protocol_sha256 != sha256_file(protocol_dir / 'protocol.json'):
        raise ValueError('protocol configuration mismatch')
    pool = audit_pool(pool_dir)
    entries = [e for e in pool['candidates'] if e['split'] == 'pilot']
    if any(e['query_id'] not in protocol['splits']['pilot'] for e in entries):
        raise ValueError('pilot split leakage')
    entries.sort(key=lambda e: (e['query_id'], e['audio_sha256']))
    if len({(e['query_id'], e['audio_sha256']) for e in entries}) != len(entries):
        raise ValueError('duplicate pilot units')
    output.mkdir(parents=True, exist_ok=True)
    silence = output / 'silence.wav'
    with wave.open(str(silence), 'wb') as f:
        f.setparams((1, 2, 16000, 32000, 'NONE', 'not compressed'))
        f.writeframes(bytes(64000))
    silence_entry = dict(candidate_id='s-' + sha256_file(silence)[:24],
                         audio_sha256=sha256_file(silence), audio_ref=str(silence.resolve()))
    assets = {}
    for e in entries + [silence_entry]:
        source = Path(e['audio_ref']) if e is silence_entry else pool_dir / e['audio_ref']
        assets[e['audio_sha256']] = prepare_audio(e['candidate_id'], source,
            e['audio_sha256'], output / 'processed').model_dump(mode='json')
    items = []
    signatures = set()

    def selected(control):
        return sorted(entries, key=lambda e: (selection_digest(protocol['seed'], 'pilot', control,
            e['query_id'], e['audio_sha256']), e['query_id'], e['audio_sha256']))[:10]

    def add(control, e, candidates, presentation='0', group=None, reverse=False, verbosity=False):
        group = group or digest([control, e['query_id'], *[c['audio_sha256'] for c in candidates],
            *([e['audio_sha256']] if control == 'silence' else [])])[:24]
        unit_id = control + '-' + group
        cs, aa, pp = [], [], []
        missing = []
        pending_captions = []
        if len(candidates) == 2:
            candidates = sorted(candidates, key=lambda c: c['audio_sha256'])
            orientation = selection_digest(protocol['seed'], 'pilot', control, e['query_id'],
                *[c['audio_sha256'] for c in candidates])
            if (int(orientation[:2], 16) & 1) ^ reverse:
                candidates = list(reversed(candidates))
        for i, c in enumerate(candidates):
            occurrence = sum(prior['audio_sha256'] == c['audio_sha256'] for prior in candidates[:i])
            cid = 'x-' + digest([unit_id, c['audio_sha256'], occurrence])[:24]
            asset = dict(assets[c['audio_sha256']], candidate_id=cid)
            aa.append(asset)
            candidate = {'candidate_id': cid}
            if config.family == 'caption_text':
                record = (captions or {}).get(c['audio_sha256'])
                if not record or record.get('state') == 'failed':
                    missing.append(c['audio_sha256'])
                    if not record:
                        pending_captions.append(c['audio_sha256'])
                else:
                    caption = record['caption']
                    provenance = dict(record['provenance'], candidate_id=cid)
                    signatures.add(captioner_signature(provenance))
                    if verbosity and c.get('verbose'):
                        provenance.update(transformation='repeat_twice', source_caption=caption,
                            original_caption_sha256=text_sha256(caption),
                            caption_sha256=text_sha256(caption + '\n' + caption))
                        caption += '\n' + caption
                    candidate['caption'] = caption
                    pp.append(provenance)
            cs.append(candidate)
        execution = None
        if not missing:
            request = JudgeRequest(request_id=unit_id, presentation_id=presentation,
                family=config.family, mode='pointwise' if len(cs) == 1 else 'pairwise',
                query=e['query'], candidates=cs)
            execution = ExecutionInput(request=request, audio_assets=aa, captions=pp).model_dump(mode='json')
        items.append(dict(unit_id=unit_id, control=control, query_id=e['query_id'],
            presentation_id=presentation, execution=execution, caption_failures=missing, caption_pending=pending_captions,
            real_audio_sha256=e['audio_sha256']))

    for e in entries:
        add('ordinary', e, [e])
    # First presentation is the ordinary judgment, second is always a new generation.
    for e in selected('repeat'):
        group = digest(['ordinary', e['query_id'], e['audio_sha256']])[:24]
        add('repeat', e, [e], '1', group=group)
        if items[-1]['execution']:
            # Reuse all candidate-local provenance from the first presentation.
            base = next(x for x in items if x['unit_id'] == 'ordinary-' + group)['execution']
            items[-1]['execution'] = {**base, 'request': {**base['request'], 'presentation_id': '1'}}
        items[-1]['repeat_of'] = 'ordinary-' + group
    pairs = [(a, b) for a, b in combinations(entries, 2) if a['query_id'] == b['query_id']]
    pairs.sort(key=lambda pair: (selection_digest(protocol['seed'], 'pilot', 'order_swap',
        pair[0]['query_id'], *sorted(c['audio_sha256'] for c in pair)),
        pair[0]['query_id'], *sorted(c['audio_sha256'] for c in pair)))
    for a, b in pairs[:10]:
        canonical = sorted([a, b], key=lambda e: e['audio_sha256'])
        add('order_swap', a, canonical)
        add('order_swap', a, canonical, '1', reverse=True)
    for control in ('identity', 'mismatch', 'silence', 'caption_verbosity'):
        if control == 'caption_verbosity' and config.family != 'caption_text':
            continue
        for e in selected(control):
            candidates = {'identity': [e, e], 'mismatch': [e, silence_entry],
                'silence': [silence_entry], 'caption_verbosity': [e, dict(e, verbose=True)]}[control]
            add(control, e, candidates, verbosity=control == 'caption_verbosity')
    for kind in ('invalid_wav', 'missing_file'):
        source = output / (kind + '.wav')
        if kind == 'invalid_wav':
            source.write_bytes(b'not-a-wav')
        elif source.exists():
            raise ValueError('missing fixture unexpectedly exists')
        # Corruption tests validate input before captioning or judging, including caption family.
        asset = prepare_audio('corrupt', source, None, output / 'processed')
        items.append(dict(unit_id=kind, control='corrupt_input', fixture_path=str(source.resolve()), fixture=asset.model_dump(mode='json'), execution=None))
    for i, e in enumerate(selected('leakage')):
        ordinary = next(x for x in items if x['control'] == 'ordinary' and
            x['query_id'] == e['query_id'] and x['real_audio_sha256'] == e['audio_sha256'])
        for kind in ('reject', 'invariance'):
            items.append(dict(unit_id=f'leakage-{kind}-{i}', control='leakage', kind=kind,
                forbidden_key=protocol['presentation']['forbidden'][i % len(protocol['presentation']['forbidden'])],
                execution=None, reference=ordinary['unit_id']))
    keys = [cache_key(ExecutionInput.model_validate(i['execution']), config)
            for i in items if i['execution'] is not None]
    if len(keys) != len(set(keys)):
        raise ValueError('scheduled generation cache collision')
    private = json.loads((pool_dir / 'private-map.json').read_text())
    slots = [s for s in private['slots'] if s['split'] == 'pilot']
    coverage = {system: dict(Counter(s['status'] for s in slots if s['system'] == system))
                for system in protocol['systems']}
    if len(signatures) > 1:
        raise ValueError('mixed captioner configurations')
    return sealed(dict(schema_version='1.0.0', split='pilot', protocol=protocol,
        protocol_dir=str(protocol_dir.resolve()),
        protocol_sha256=config.protocol_sha256, config_sha256=digest(config.model_dump(mode='json')),
        pool_sha256=digest(pool), captioner_signature=next(iter(signatures), None),
        caption_records_sha256=digest(captions) if captions is not None else None,
        caption_records=captions,
        coverage=coverage, ranked_slots=len(slots), eligible_units=len(entries), items=items))


def mapped_preference(judgment, execution):
    if not judgment or judgment.status != 'ok':
        return None
    if judgment.preference == 'tie':
        return 'tie'
    index = {'first': 0, 'second': 1}.get(judgment.preference)
    return execution.audio_assets[index].source_audio_sha256 if index is not None else None


def metric(numerator, denominator, threshold, maximum=False):
    passed = denominator > 0 and ((Fraction(numerator, denominator) <= Fraction(str(threshold)))
        if maximum else (Fraction(numerator, denominator) >= Fraction(str(threshold))))
    return dict(numerator=numerator, denominator=denominator, threshold=threshold,
                comparison='<=' if maximum else '>=', passed=passed)


def summarize(plan, config, directory):
    verify_seal(plan)
    if plan['split'] != 'pilot' or plan['config_sha256'] != digest(config.model_dump(mode='json')):
        raise ValueError('pilot configuration mismatch')
    protocol_dir = Path(plan['protocol_dir'])
    if load_protocol(protocol_dir) != plan['protocol'] or sha256_file(protocol_dir / 'protocol.json') != config.protocol_sha256:
        raise ValueError('frozen protocol changed')
    keys = [cache_key(ExecutionInput.model_validate(i['execution']), config)
            for i in plan['items'] if i['execution'] is not None]
    if len(keys) != len(set(keys)):
        raise ValueError('scheduled generation cache collision')
    results, manifests, evidence = {}, {}, {}
    missing, unavailable = [], []
    for item in plan['items']:
        if item['execution'] is None:
            if item.get('caption_pending'):
                missing.append(item['unit_id'])
            continue
        execution = ExecutionInput.model_validate(item['execution'])
        key = cache_key(execution, config)
        path = Path(directory) / f'{key}.json'
        if not path.exists():
            path = Path(directory) / 'input-failures' / f'{key}.json'
        identity = (item['unit_id'], item.get('presentation_id', '0'))
        if not path.exists():
            missing.append(':'.join(identity))
            continue
        manifest = Runner.load(path)
        if manifest.execution != execution or manifest.config != config:
            raise ValueError('manifest differs from scheduled execution')
        evidence[str(path.resolve())] = sha256_file(path)
        manifests[identity] = manifest
        judgment = manifest.attempts[-1].judgment if manifest.attempts else None
        results[identity] = (judgment, execution)
        if manifest.state not in ('complete', 'failed'):
            missing.append(':'.join(identity))
        if judgment and judgment.error and judgment.error.code in {
            'unavailable_credentials', 'zero_charge_unverified', 'connection', 'provider_5xx', 'rate_limit',
            'resource_unavailable'}:
            unavailable.append(':'.join(identity))
    groups = defaultdict(list)
    for item in plan['items']:
        groups[item['control']].append(item)
    def result(item):
        return results.get((item['unit_id'], item.get('presentation_id', '0')), (None, None))
    def score(item):
        j, _ = result(item)
        return j.candidates[0].semantic_match.score if j and j.status == 'ok' else None
    def preference(item):
        return mapped_preference(*result(item))
    ordinary = groups['ordinary']
    nums = [sum(score(i) is not None for i in ordinary),
            sum(bool(result(i)[0] and result(i)[0].status == 'error') for i in ordinary)]
    repeats = 0
    for item in groups['repeat']:
        base = next(i for i in ordinary if i['unit_id'] == item['repeat_of'])
        a, b = score(base), score(item)
        repeats += a is not None and b is not None and abs(a-b) <= 1
    pairs = defaultdict(list)
    for i in groups['order_swap']:
        pairs[i['unit_id']].append(i)
    order = sum(len(v) == 2 and preference(v[0]) is not None and preference(v[0]) == preference(v[1]) for v in pairs.values())
    nums += [repeats, order,
        sum(preference(i) == 'tie' for i in groups['identity']),
        sum(preference(i) == i['real_audio_sha256'] for i in groups['mismatch']),
        sum((score(i) is not None and score(i) <= 2) or
            bool(result(i)[0] and result(i)[0].status == 'abstain' and
                 result(i)[0].candidates[0].semantic_match.status == 'abstain') for i in groups['silence'])]
    # Corrupt fixtures and leakage checks are deterministic pre-provider validations.
    checks = []
    for i in groups['corrupt_input']:
        checks.append(dict(unit_id=i['unit_id'], passed=prepare_audio('corrupt', Path(i['fixture_path']), None, Path(directory) / 'fixture-checks').status in ('error', 'missing'), provider_attempts=0))
    nums.append(sum(c['passed'] for c in checks))
    leakage = []
    for i in groups['leakage']:
        base = next(x for x in ordinary if x['unit_id'] == i['reference'])
        passed = False
        if base['execution']:
            execution = ExecutionInput.model_validate(base['execution'])
            if i['kind'] == 'reject':
                fixture = execution.request.model_dump(mode='json')
                fixture[i['forbidden_key']] = 'private-fixture'
                try:
                    JudgeRequest.model_validate(fixture)
                except ValueError:
                    passed = True
            else:
                # Membership is private and cannot enter the strict ExecutionInput transport.
                private_a = dict(execution=base['execution'], system='A', rank=1, membership=['A'])
                private_b = dict(execution=base['execution'], system='D', rank=5, membership=['B','D'])
                a, b = (ExecutionInput.model_validate(v['execution']) for v in (private_a, private_b))
                passed = to_payload(a, config) == to_payload(b, config) and cache_key(a, config) == cache_key(b, config)
        leakage.append(dict(unit_id=i['unit_id'], passed=passed, provider_attempts=0))
    nums += [sum(c['passed'] for c in leakage), sum(preference(i) == 'tie' for i in groups['caption_verbosity'])]
    thresholds = plan['protocol']['pilot']['go_thresholds']
    names = ['rated_semantic_fraction_at_least', 'permanent_error_fraction_at_most',
        'semantic_repeat_absolute_difference_at_most_1_fraction_at_least',
        'order_consistency_fraction_at_least', 'identity_tie_fraction_at_least',
        'real_over_silence_fraction_at_least', 'silence_correct_fraction_at_least',
        'corrupt_input_success_fraction', 'leakage_success_fraction',
        'caption_verbosity_tie_fraction_at_least']
    denominators = [len(ordinary), len(ordinary), 10, 10, 10, 10, 10, 2, 20, 10]
    metrics = {name: metric(n, d, thresholds[name], maximum='at_most' in name and name.startswith('permanent'))
               for name, n, d in zip(names, nums, denominators)}
    if config.family != 'caption_text':
        metrics[names[-1]] = dict(result='not_applicable')
    sufficient = len(ordinary) >= 10 and len(groups['repeat']) == 10 and len(pairs) == 10
    passed = sufficient and all(m.get('passed', True) for m in metrics.values())
    expected_counts = dict(ordinary=plan['eligible_units'], repeat=10, order_swap=20, identity=10, mismatch=10, silence=10, corrupt_input=2, leakage=20)
    if config.family == 'caption_text':
        expected_counts['caption_verbosity'] = 10
    if {k: len(v) for k, v in groups.items() if v} != expected_counts:
        raise ValueError('incomplete scheduled pilot controls')
    decision = 'pending' if missing or unavailable else 'go' if passed else 'no-go'
    attempts = [a for m in manifests.values() for a in m.attempts]
    judgments = [j for j, _ in results.values() if j]
    usage = Counter()
    for a in attempts:
        for k, v in a.usage.items():
            if k.endswith('_tokens') and type(v) is int:
                usage[k] += v
        for k, v in a.usage.get('provider_usage', {}).items():
            if type(v) is int:
                usage[k] += v
    caption_usage = [r.get('usage', {}) for r in (plan.get('caption_records') or {}).values()]
    caption_generation = dict(records=len(caption_usage), failed=sum(r.get('state') == 'failed'
        for r in (plan.get('caption_records') or {}).values()),
        input_tokens=sum(u.get('input_tokens', 0) for u in caption_usage),
        output_tokens=sum(u.get('output_tokens', 0) for u in caption_usage),
        generation_seconds=sum(u.get('generation_seconds', 0) for u in caption_usage),
        model_load_seconds=sum(u.get('load_seconds', 0) for u in caption_usage), monetary_cost=0)
    return sealed(dict(decision=decision, metrics=metrics, caption_generation=caption_generation, sufficient=sufficient,
        config_sha256=plan['config_sha256'], protocol_sha256=plan['protocol_sha256'],
        pool_sha256=plan['pool_sha256'], captioner_signature=plan['captioner_signature'],
        plan_sha256=plan['sha256'], evidence=evidence, missing=missing, unavailable=unavailable,
        coverage=plan['coverage'], ranked_slots=plan['ranked_slots'], eligible_units=len(ordinary),
        scheduled_requests=sum(i['execution'] is not None or bool(i.get('caption_failures')) for i in plan['items']),
        caption_failed_presentations=sum(bool(i.get('caption_failures')) for i in plan['items']),
        provider_attempts=sum(a.usage.get('provider_attempted') is True for a in attempts),
        errors=sum(j.status == 'error' for j in judgments), abstentions=sum(j.status == 'abstain' for j in judgments),
        unsupported_dimensions=sum(getattr(c, d).status == 'unsupported' for j in judgments for c in j.candidates
            for d in ('semantic_match','musical_fit','production_usability')),
        latency_seconds=sum(a.latency_seconds - float(a.usage.get('load_seconds', 0)) for a in attempts),
        model_load_seconds=sum(float(a.usage.get('load_seconds', 0)) for a in attempts),
        token_usage=dict(usage), monetary_cost=None if config.family == 'hosted_audio' else 0,
        unmeasured_costs=['electricity', 'hardware'], human_usable_observations=0,
        human_agreement=None, deterministic_checks=checks + leakage))


def make_receipt(summary, plan_path, config, directory):
    verify_seal(summary)
    return sealed(dict(decision=summary['decision'], summary=summary,
        plan_path=str(Path(plan_path).resolve()), output_dir=str(Path(directory).resolve()),
        config=config.model_dump(mode='json')))


def validate_go_receipt(receipt, config, pool, signature=None):
    verify_seal(receipt)
    if receipt['decision'] != 'go' or receipt['config'] != config.model_dump(mode='json'):
        raise ValueError('missing, failed or stale exact-configuration pilot go')
    plan = json.loads(Path(receipt['plan_path']).read_text())
    current = summarize(plan, config, Path(receipt['output_dir']))
    if current != receipt['summary'] or current['decision'] != 'go':
        raise ValueError('pilot evidence changed')
    if digest(pool) != current['pool_sha256'] or config.protocol_sha256 != current['protocol_sha256']:
        raise ValueError('pool or protocol changed')
    if signature != current['captioner_signature']:
        raise ValueError('captioner changed')


def validate_final_gate(plan, receipt, config):
    verify_seal(plan)
    # Final planning must carry the original public pool to validate exact identity.
    if plan['split'] != 'final' or plan['config_sha256'] != digest(config.model_dump(mode='json')):
        raise ValueError('final configuration mismatch')
    validate_go_receipt(receipt, config, plan['pool'], plan.get('captioner_signature'))
    if plan['protocol_sha256'] != config.protocol_sha256:
        raise ValueError('final protocol mismatch')

    protocol = load_protocol(Path(json.loads(Path(receipt['plan_path']).read_text())['protocol_dir']))
    allowed = {(e['query_id'], e['audio_sha256']) for e in plan['pool']['candidates'] if e['split'] == 'final'}
    for item in plan['items']:
        if item.get('execution') is None:
            continue
        execution = ExecutionInput.model_validate(item['execution'])
        query_id = item['query_id']
        if query_id not in protocol['splits']['final']:
            raise ValueError('final query split leakage')
        if item['control'] in ('ordinary', 'repeat', 'order_swap', 'identity', 'caption_verbosity'):
            if any((query_id, a.source_audio_sha256) not in allowed for a in execution.audio_assets):
                raise ValueError('final audio split leakage')
