import json
from collections import Counter
from pathlib import Path

import pytest

from musa.judging.configuration import build_config
from musa.judging.contracts import (ExecutionInput, JudgeJudgment, CandidateRating, DimensionRating,
    AdapterResult, cache_key, digest)
from musa.judging.protocol import sha256_file
from musa.judging.runner import Runner, atomic_json
from musa.judging.study import (prepare_pilot, summarize, metric, sealed, validate_go_receipt,
    make_receipt, mapped_preference)


@pytest.fixture
def pilot(tmp_path):
    import wave
    pool_dir = tmp_path / 'pool'
    pool_dir.mkdir()
    entries, audio = [], {}
    for i in range(12):
        path = pool_dir / f'{i}.wav'
        with wave.open(str(path), 'wb') as f:
            f.setparams((1, 2, 16000, 160, 'NONE', 'none'))
            f.writeframes((i + 1).to_bytes(2, 'little') * 160)
        h = sha256_file(path)
        audio[path.name] = h
        entries.append(dict(candidate_id=f'c{i}', audio_sha256=h, audio_ref=path.name,
            query_id='listen-02', query={'text':'warm bass'}, split='pilot'))
    pool = dict(candidates=entries)
    atomic_json(pool_dir / 'pool.json', pool)
    atomic_json(pool_dir / 'private-map.json', {'slots':[dict(split='pilot',system='A',status='ready')]*75})
    artifacts = {p: sha256_file(pool_dir / p) for p in ('pool.json','private-map.json')}
    atomic_json(pool_dir / 'manifest.json', dict(audio=audio, artifacts=artifacts))
    protocol = Path('benchmarks/judges/v1.2')
    config = build_config('local_audio', protocol, device='cpu')
    plan = prepare_pilot(pool_dir, protocol, config, tmp_path / 'prepared')
    return pool_dir, config, plan


def test_deterministic_counts_repeat_reverse_identity_isolation(pilot, tmp_path):
    pool_dir, config, plan = pilot
    assert prepare_pilot(pool_dir, Path('benchmarks/judges/v1.2'), config, tmp_path/'prepared') == plan
    assert Counter(i['control'] for i in plan['items']) == dict(ordinary=12, repeat=10,
        order_swap=20, identity=10, mismatch=10, silence=10, corrupt_input=2, leakage=20)
    keys = [cache_key(ExecutionInput.model_validate(i['execution']), config)
            for i in plan['items'] if i['execution']]
    assert len(keys) == len(set(keys))
    for item in plan['items']:
        if not item['execution']:
            continue
        ex = ExecutionInput.model_validate(item['execution'])
        assert item['query_id'] == 'listen-02'
        if item['control'] == 'identity':
            a,b = ex.audio_assets
            assert a.candidate_id != b.candidate_id and a.processed_audio_sha256 == b.processed_audio_sha256
        if item['control'] == 'repeat':
            first = next(x for x in plan['items'] if x['unit_id'] == item['repeat_of'])
            assert cache_key(ex, config) != cache_key(ExecutionInput.model_validate(first['execution']), config)


def test_exact_thresholds():
    assert metric(9,10,.9)['passed']
    assert not metric(899,1000,.9)['passed']
    assert metric(1,20,.05,True)['passed']
    assert not metric(2,39,.05,True)['passed']


class Perfect:
    def judge(self, ex, config):
        ratings = []
        for asset in ex.audio_assets:
            import soundfile as sf
            import numpy as np
            silent = not np.any(sf.read(asset.path)[0])
            rating = DimensionRating(status='rated', score=1 if silent else 4, evidence='Synthetic test only')
            ratings.append(CandidateRating(candidate_id=asset.candidate_id, semantic_match=rating,
                musical_fit=rating, production_usability=rating))
        preference = 'not_applicable'
        if len(ratings)==2:
            a,b = [r.semantic_match.score for r in ratings]
            preference = 'tie' if a == b else 'first' if a > b else 'second'
        judgment = JudgeJudgment(**{k:getattr(ex.request,k) for k in
            ('request_id','presentation_id','family','mode')}, candidates=ratings, status='ok',preference=preference)
        return AdapterResult(judgment=judgment, raw_response=judgment.model_dump_json(), usage={'provider_attempted':True})


def test_saved_recomputation_receipt_tamper_and_resume(pilot, tmp_path):
    pool_dir, config, plan = pilot
    directory = tmp_path/'runs'
    assert summarize(plan, config, directory)['decision'] == 'pending'
    runner = Runner(directory)
    for item in plan['items']:
        if item['execution']:
            ex = ExecutionInput.model_validate(item['execution'])
            first = runner.run(ex, config, Perfect())
            assert runner.run(ex, config, Perfect()) == first
    summary = summarize(plan, config, directory)
    assert summary['decision'] == 'go'
    assert summary['provider_attempts'] == summary['scheduled_requests'] == 72
    assert len(list(directory.glob('*.json'))) == 72
    assert all(c['passed'] for c in summary['deterministic_checks'])
    path = tmp_path/'plan.json'
    atomic_json(path,plan)
    atomic_json(tmp_path/'config.json',config.model_dump(mode='json'))
    atomic_json(tmp_path/'summary.json',summary)
    import runpy
    runpy.run_path('scripts/verify_judge_pilot.py')['verify'](tmp_path)
    receipt = make_receipt(summary,path,config,directory)
    atomic_json(tmp_path/'receipt.json',receipt)
    bundle=tmp_path/'export.json'
    runpy.run_path('scripts/export_judge_pilot.py')['export'](tmp_path,bundle)
    runpy.run_path('scripts/verify_judge_pilot.py')['verify'](bundle,artifact=True)
    pool = json.loads((pool_dir/'pool.json').read_text())
    validate_go_receipt(receipt,config,pool)
    receipt['summary']['decision']='no-go'
    with pytest.raises(ValueError):
        validate_go_receipt(receipt,config,pool)
    receipt=sealed({k:v for k,v in receipt.items() if k!='sha256'})
    with pytest.raises(ValueError,match='evidence changed'):
        validate_go_receipt(receipt,config,pool)
    file = next(directory.glob('*.json'))
    file.write_text('{}')
    with pytest.raises((ValueError,KeyError)):
        summarize(plan,config,directory)


def test_caption_failure_keeps_all_scheduled_controls(pilot,tmp_path):
    pool_dir, _, _ = pilot
    config = build_config('caption_text',Path('benchmarks/judges/v1.2'),device='cpu')
    plan = prepare_pilot(pool_dir,Path('benchmarks/judges/v1.2'),config,tmp_path/'captions',{e['audio_sha256']:{'state':'failed'} for e in json.loads((pool_dir/'pool.json').read_text())['candidates']})
    assert sum(i['control']=='caption_verbosity' for i in plan['items'])==10
    summary = summarize(plan,config,tmp_path/'runs')
    assert summary['decision']=='pending'  # Silence caption is missing, not a measured failure.
    assert summary['caption_failed_presentations']==82
    records = {a['source_audio_sha256']:{'state':'failed'} for i in pilot[2]['items'] if i['execution'] for a in i['execution']['audio_assets']}
    failed = prepare_pilot(pool_dir,Path('benchmarks/judges/v1.2'),config,tmp_path/'failed',records)
    assert summarize(failed,config,tmp_path/'runs')['decision']=='no-go'
    assert summary['metrics']['rated_semantic_fraction_at_least']['denominator']==12


def test_reversed_preference_maps_to_audio_identity(pilot):
    _, config, plan = pilot
    order = [i for i in plan['items'] if i['control']=='order_swap'][:2]
    first, second = [ExecutionInput.model_validate(i['execution']) for i in order]
    assert first.request.candidates == list(reversed(second.request.candidates))
    assert first.audio_assets == list(reversed(second.audio_assets))
    a = Perfect().judge(first,config).judgment
    b = Perfect().judge(second,config).judgment
    a = a.model_copy(update={'preference':'first'})
    b = b.model_copy(update={'preference':'second'})
    assert mapped_preference(a,first)==mapped_preference(b,second)
    b = b.model_copy(update={'preference':'first'})
    assert mapped_preference(a,first)!=mapped_preference(b,second)


def test_missing_or_failed_receipts_block_final(pilot):
    pool_dir, config, plan = pilot
    pool = json.loads((pool_dir/'pool.json').read_text())
    with pytest.raises(ValueError):
        validate_go_receipt({},config,pool)
    with pytest.raises(ValueError):
        validate_go_receipt(sealed(dict(decision='no-go',config=config.model_dump(mode='json'))),config,pool)


def test_final_gate_rejects_pilot_audio(pilot,tmp_path,monkeypatch):
    from musa.judging import study
    pool_dir,config,plan=pilot
    path=tmp_path/'pilot.json'
    atomic_json(path,plan)
    # Isolate the final-split check from the independently tested receipt replay.
    monkeypatch.setattr(study,'validate_go_receipt',lambda *a:None)
    final=sealed(dict(split='final',config_sha256=plan['config_sha256'],
        protocol_sha256=plan['protocol_sha256'],pool=json.loads((pool_dir/'pool.json').read_text()),items=plan['items']))
    with pytest.raises(ValueError,match='split leakage'):
        study.validate_final_gate(final,{'plan_path':str(path)},config)


def test_failed_caption_mapping_preserves_raw_attempt_usage(pilot,tmp_path):
    import runpy
    from types import SimpleNamespace
    _,config,plan=pilot
    asset=ExecutionInput.model_validate(plan['items'][0]['execution']).audio_assets[0]
    identity=dict(source_audio_sha256=asset.source_audio_sha256,
                  processed_audio_sha256=asset.processed_audio_sha256,config=config.model_dump(mode='json'))
    record=dict(attempts=[dict(state='failed',usage={'input_tokens':12,'output_tokens':3},raw_response='truncated')])
    atomic_json(tmp_path/(digest(identity)+'.json'),dict(record=record,sha256=digest(record)))
    helper=runpy.run_path('scripts/generate_judge_captions.py')['failed_caption_record']
    failed=helper(asset,config,SimpleNamespace(directory=tmp_path),ValueError())
    assert failed['state']=='failed' and failed['usage']['input_tokens']==12
    assert failed['attempts'][0]['raw_response']=='truncated'


def test_caption_verbosity_preserves_captioner_and_repeats_exact_text(pilot,tmp_path):
    from musa.judging.contracts import text_sha256
    from musa.judging.study import captioner_signature
    pool_dir,_,direct=pilot
    protocol=Path('benchmarks/judges/v1.2')
    captioner=build_config('local_audio',protocol,device='cpu',caption_generation=True)
    config=build_config('caption_text',protocol,device='cpu')
    records={}
    for item in direct['items']:
        if not item['execution']: continue
        for asset in item['execution']['audio_assets']:
            caption='A warm bass loop.'
            provenance=dict(candidate_id='original',source_audio_sha256=asset['source_audio_sha256'],
                processed_audio_sha256=asset['processed_audio_sha256'],caption_sha256=text_sha256(caption),
                generation_model_id=captioner.model_id,generation_model_revision=captioner.model_revision,
                generation_prompt=captioner.prompt,generation_prompt_sha256=captioner.prompt_sha256,
                preprocessing=captioner.preprocessing,decoding=captioner.decoding,
                environment=captioner.environment,seed=captioner.seed)
            records[asset['source_audio_sha256']]=dict(caption=caption,provenance=provenance)
    plan=prepare_pilot(pool_dir,protocol,config,tmp_path/'caption-plan',records)
    assert plan['captioner_signature']==captioner_signature(next(iter(records.values()))['provenance'])
    controls=[i for i in plan['items'] if i['control']=='caption_verbosity']
    assert len(controls)==10
    for item in controls:
        ex=ExecutionInput.model_validate(item['execution'])
        assert sorted(p.transformation for p in ex.captions)==['identity','repeat_twice']
        assert sorted(c.caption for c in ex.request.candidates)==['A warm bass loop.','A warm bass loop.\nA warm bass loop.']


def test_selection_is_independent_of_pool_serialization_order(pilot,tmp_path):
    pool_dir,config,original=pilot
    pool=json.loads((pool_dir/'pool.json').read_text())
    pool['candidates'].reverse()
    atomic_json(pool_dir/'pool.json',pool)
    manifest=json.loads((pool_dir/'manifest.json').read_text())
    manifest['artifacts']['pool.json']=sha256_file(pool_dir/'pool.json')
    atomic_json(pool_dir/'manifest.json',manifest)
    changed=prepare_pilot(pool_dir,Path('benchmarks/judges/v1.2'),config,tmp_path/'prepared')
    assert changed['items']==original['items']


def test_execution_pacing_floor_and_cli_identity(pilot):
    import runpy
    _,config,_=pilot
    validate=runpy.run_path('scripts/run_judges.py')['validate_execution_policy']
    config.environment['minimum_request_interval_seconds']=10
    config.environment['execution_cli_sha256']=sha256_file(Path('scripts/run_judges.py'))
    assert validate(config,0)==10
    assert validate(config,12)==12
    for value in (-1,float('nan'),float('inf')):
        with pytest.raises(ValueError): validate(config,value)
    config.environment['execution_cli_sha256']='0'*64
    with pytest.raises(ValueError,match='CLI identity'): validate(config,10)


def test_unavailable_local_resource_remains_pending(pilot,tmp_path):
    from musa.judging.contracts import error_judgment
    _,config,plan=pilot
    class Unavailable:
        def judge(self,ex,config):
            return AdapterResult(judgment=error_judgment(ex.request,'resource_unavailable','No device'),
                usage={'provider_attempted':False})
    runner=Runner(tmp_path/'runs')
    for item in plan['items']:
        if item['execution']:
            runner.run(ExecutionInput.model_validate(item['execution']),config,Unavailable())
    s=summarize(plan,config,tmp_path/'runs')
    assert s['decision']=='pending' and not s['missing']
