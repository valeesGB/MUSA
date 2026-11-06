import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from musa.judging.contracts import (
    AdapterResult, CandidateRating, DimensionRating, ExecutionInput, JudgeCandidate,
    JudgeJudgment, JudgeQuery, JudgeRequest, RunConfig, error_judgment, text_sha256,
)
from musa.judging.runner import Runner, prepare_audio


def setup_input(tmp_path, **config_changes):
    source = tmp_path / 'source.wav'
    sf.write(source, np.ones(3200) * .1, 16000, subtype='PCM_16')
    asset = prepare_audio('opaque', source, hashlib.sha256(source.read_bytes()).hexdigest(), tmp_path / 'processed')
    request = JudgeRequest(request_id='request', presentation_id='first', family='local_audio', mode='pointwise',
        query=JudgeQuery(text='warm bass'), candidates=[JudgeCandidate(candidate_id='opaque')])
    execution = ExecutionInput(request=request, audio_assets=[asset])
    cfg = dict(family='local_audio',model_id='test',model_revision='pinned',protocol_sha256='a'*64,rubric_sha256='b'*64,
        prompt='prompt',prompt_sha256=text_sha256('prompt'),preprocessing={'sample_rate':16000},decoding={},
        environment={'implementation_sha256':'c'*64,'package_lock_sha256':'d'*64})
    cfg.update(config_changes)
    return source, execution, RunConfig(**cfg)


def success(execution):
    r = DimensionRating(status='rated', score=4, evidence='Warm bass timbre')
    q = execution.request
    return AdapterResult(judgment=JudgeJudgment(request_id=q.request_id,presentation_id=q.presentation_id,
        family=q.family,mode=q.mode,candidates=[CandidateRating(candidate_id='opaque',semantic_match=r,musical_fit=r,production_usability=r)],
        status='ok',preference='not_applicable'),raw_response='synthetic',usage={'provider_attempted':True})


class FakeAdapter:
    def __init__(self, responses=None):
        self.calls = 0
        self.responses = responses or []

    def judge(self, execution, config):
        self.calls += 1
        response = self.responses.pop(0) if self.responses else None
        if isinstance(response, BaseException):
            raise response
        return response or success(execution)


def test_success_reuses_only_verified_cache_and_behavior_changes_invalidate(tmp_path):
    _, execution, config = setup_input(tmp_path)
    adapter = FakeAdapter()
    runner = Runner(tmp_path / 'run')
    first = runner.run(execution, config, adapter)
    assert runner.run(execution, config, adapter) == first
    assert adapter.calls == 1
    changed = config.model_copy(update={'model_revision':'other'})
    assert runner.run(execution, changed, adapter).cache_key != first.cache_key
    assert adapter.calls == 2
    Path(execution.audio_assets[0].path).write_bytes(b'corrupted')
    bad = runner.run(execution, config, adapter)
    assert bad.state == 'failed' and adapter.calls == 2
    assert bad.attempts[-1].usage['provider_attempted'] is False


def test_interruption_reserves_attempt_and_resumes_without_duplicate_success(tmp_path):
    _, execution, config = setup_input(tmp_path)
    adapter = FakeAdapter([KeyboardInterrupt()])
    runner = Runner(tmp_path / 'run', sleep=lambda _:None)
    with pytest.raises(KeyboardInterrupt):
        runner.run(execution, config, adapter)
    persisted = Runner.load(next((tmp_path / 'run').glob('*.json')))
    assert persisted.state == 'running' and persisted.attempts[0].status == 'interrupted'
    final = runner.run(execution, config, adapter)
    assert final.state == 'complete' and len(final.attempts) == 2
    runner.run(execution, config, adapter)
    assert adapter.calls == 2


def test_transient_retry_bounded_and_permanent_failure_not_retried(tmp_path):
    _, execution, config = setup_input(tmp_path)
    retry = AdapterResult(judgment=error_judgment(execution.request,'rate_limit','Retry later',True),usage={'provider_attempted':True})
    adapter = FakeAdapter([retry,retry,retry])
    sleeps = []
    runner = Runner(tmp_path / 'run',sleep=sleeps.append)
    result = runner.run(execution,config,adapter)
    assert result.state == 'failed' and len(result.attempts) == 3 and sleeps == [1.0,2.0]
    runner.run(execution,config,adapter)
    assert adapter.calls == 3
    permanent = FakeAdapter([AdapterResult(judgment=error_judgment(execution.request,'malformed_output','Invalid JSON',True))])
    result = Runner(tmp_path / 'permanent').run(execution,config,permanent)
    assert result.state == 'failed' and permanent.calls == 1


def test_timeout_retries_and_foreign_output_is_permanent(tmp_path):
    _, execution, config = setup_input(tmp_path)
    adapter = FakeAdapter([TimeoutError()])
    result = Runner(tmp_path / 'run',sleep=lambda _:None).run(execution,config,adapter)
    assert len(result.attempts) == 2 and result.attempts[0].error.code == 'timeout'
    wrong = success(execution)
    wrong.judgment.request_id = 'foreign'
    result = Runner(tmp_path / 'wrong').run(execution,config,FakeAdapter([wrong]))
    assert result.state == 'failed' and result.attempts[0].error.code == 'adapter_error'


def test_corrupt_cache_is_rejected_and_one_writer_enforced(tmp_path):
    _, execution, config = setup_input(tmp_path)
    runner = Runner(tmp_path / 'run')
    runner.run(execution,config,FakeAdapter())
    path = next((tmp_path / 'run').glob('*.json'))
    d = json.loads(path.read_text())
    d['manifest']['attempts'][0]['usage']['tokens'] = 99
    path.write_text(json.dumps(d))
    with pytest.raises(ValueError,match='corrupt judge cache'):
        runner.run(execution,config,FakeAdapter())
    with runner._writer():
        with pytest.raises(RuntimeError,match='already has a writer'):
            Runner(tmp_path / 'run').run(execution,config,FakeAdapter())


def test_preprocessing_mean_resample_no_crop_and_source_rehash(tmp_path):
    source = tmp_path / 'stereo.wav'
    sf.write(source,np.column_stack([np.ones(8000)*.6,np.ones(8000)*.2]),8000,subtype='FLOAT')
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    asset = prepare_audio('opaque',source,sha,tmp_path / 'processed')
    data, rate = sf.read(asset.path)
    assert b'PEAK' not in Path(asset.path).read_bytes()[:80]
    again = prepare_audio('opaque',source,sha,tmp_path / 'processed')
    assert again.processed_audio_sha256 == asset.processed_audio_sha256
    assert rate == 16000 and data.ndim == 1 and len(data) == 16000
    assert data[100:-100].mean() == pytest.approx(.4,abs=1e-4)
    assert prepare_audio('opaque',source,'a'*64,tmp_path / 'processed').status == 'error'
    long = tmp_path / 'long.wav'
    sf.write(long,np.zeros(480001),16000)
    assert 'input_limit' in prepare_audio('opaque',long,None,tmp_path / 'processed').error
    source.write_bytes(b'not-a-wav')
    assert prepare_audio('opaque',source,None,tmp_path / 'processed').status == 'error'
    assert prepare_audio('opaque',tmp_path / 'missing',None,tmp_path / 'processed').status == 'missing'


def test_corrupt_and_missing_inputs_have_zero_inference(tmp_path):
    source,execution,config = setup_input(tmp_path)
    adapter = FakeAdapter()
    source.write_bytes(b'not-a-wav')
    execution.audio_assets = [prepare_audio('opaque',source,None,tmp_path / 'processed')]
    result = Runner(tmp_path / 'run').run(execution,config,adapter)
    assert result.state == 'failed' and adapter.calls == 0
    assert result.attempts[0].usage['provider_attempted'] is False
