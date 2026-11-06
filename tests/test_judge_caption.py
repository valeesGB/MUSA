import json
from pathlib import Path
import runpy
import pytest
from musa.judging.caption import CaptionCache,TextCaptionAdapter
from musa.judging.contracts import AudioAsset,text_sha256
from musa.judging.qwen_runtime import QwenRuntime

helpers=runpy.run_path(str(Path(__file__).with_name('test_judge_contracts.py')))


class FakeRuntime:
    def __init__(self,text='Bass plays.'):
        self.text=text
        self.calls=[]
    def generate_audio(self,prompt,paths,config):
        self.calls.append((prompt,paths))
        return self.text,{'provider_attempted':True,'output_tokens':3}
    def generate_text(self,prompt,config):
        self.calls.append(prompt)
        return self.text,{'provider_attempted':True}


def test_caption_generation_independence_cache_and_tamper(tmp_path):
    execution,config=helpers['setup']()
    file=tmp_path/'audio.wav';file.write_bytes(b'fixture')
    asset=AudioAsset(candidate_id='opaqueA',source_audio_sha256='a'*64,processed_audio_sha256=text_sha256('fixture'),path=str(file),status='ready')
    runtime=FakeRuntime()
    cache=CaptionCache(tmp_path/'cache',runtime)
    caption,provenance,_=cache.generate(asset,config)
    assert caption=='Bass plays.' and provenance.processed_audio_sha256==asset.processed_audio_sha256
    assert runtime.calls==[(config.prompt,[str(file)])]
    caption2,provenance2,_=cache.generate(asset.model_copy(update={'candidate_id':'differentOpaque'}),config)
    assert caption2==caption and provenance2.candidate_id=='differentOpaque' and len(runtime.calls)==1
    path=next((tmp_path/'cache').glob('*.json'))
    body=json.loads(path.read_text());body['record']['caption']='poison';path.write_text(json.dumps(body))
    with pytest.raises(ValueError,match='corrupt'): cache.generate(asset,config)


def test_caption_cache_interruption_requires_explicit_retry(tmp_path):
    _,config=helpers['setup']()
    file=tmp_path/'audio.wav';file.write_bytes(b'fixture')
    asset=AudioAsset(candidate_id='opaqueA',source_audio_sha256='a'*64,processed_audio_sha256=text_sha256('fixture'),path=str(file),status='ready')
    class Interrupted(FakeRuntime):
        def generate_audio(self,*args): raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt): CaptionCache(tmp_path/'cache',Interrupted()).generate(asset,config)
    runtime=FakeRuntime()
    with pytest.raises(RuntimeError): CaptionCache(tmp_path/'cache',runtime).generate(asset,config)
    assert not runtime.calls
    CaptionCache(tmp_path/'cache',runtime).generate(asset,config,retry_interrupted=True)
    record=json.loads(next((tmp_path/'cache').glob('*.json')).read_text())['record']
    assert len(record['attempts'])==2 and record['attempts'][0]['state']=='interrupted'


@pytest.mark.parametrize('raw',['```json\n{}\n```','not json','{}','{"status":"ok","status":"error"}'])
def test_text_judge_malformed_permanent(raw):
    execution,config=helpers['setup']('caption_text')
    result=TextCaptionAdapter(FakeRuntime(raw)).judge(execution,config)
    assert result.judgment.status=='error' and not result.judgment.error.retryable
    assert result.raw_response==raw
    assert all(c.semantic_match.score is None for c in result.judgment.candidates)


def test_text_judge_valid_and_wrong_identity():
    execution,config=helpers['setup']('caption_text')
    output=helpers['judgment'](execution).model_dump_json()
    runtime=FakeRuntime(output)
    result=TextCaptionAdapter(runtime).judge(execution,config)
    assert result.judgment.status=='ok'
    assert '/private' not in runtime.calls[0] and 'implementation_sha256' not in runtime.calls[0]
    wrong=json.loads(output);wrong['request_id']='other'
    assert TextCaptionAdapter(FakeRuntime(json.dumps(wrong))).judge(execution,config).judgment.status=='error'


def test_runtime_rejects_unpinned_identity_without_loading():
    with pytest.raises(ValueError,match='frozen'): QwenRuntime('arbitrary/model','main')


def test_caption_timeout_and_bounded_attempts(tmp_path):
    execution,config=helpers['setup']('caption_text')
    class Timeout(FakeRuntime):
        def generate_text(self,*args): return 'late raw',{'provider_attempted':True,'timeout_exceeded':True}
        def generate_audio(self,*args): return 'late caption',{'provider_attempted':True,'timeout_exceeded':True}
    result=TextCaptionAdapter(Timeout()).judge(execution,config)
    assert result.judgment.error.code=='timeout' and result.judgment.error.retryable
    assert result.raw_response=='late raw'
    file=tmp_path/'audio.wav';file.write_bytes(b'fixture')
    asset=AudioAsset(candidate_id='opaqueA',source_audio_sha256='a'*64,processed_audio_sha256=text_sha256('fixture'),path=str(file),status='ready')
    cache=CaptionCache(tmp_path/'cache',Timeout())
    for _ in range(config.max_attempts):
        with pytest.raises(TimeoutError): cache.generate(asset,config,retry_interrupted=True)
    with pytest.raises(RuntimeError,match='budget'): cache.generate(asset,config,retry_interrupted=True)
    record=json.loads(next((tmp_path/'cache').glob('*.json')).read_text())['record']
    assert len(record['attempts'])==3 and record['attempts'][0]['raw_response']=='late caption'


def test_caption_cache_rejects_second_writer(tmp_path):
    import fcntl
    execution,config=helpers['setup']()
    cache=CaptionCache(tmp_path,FakeRuntime())
    with (tmp_path/'.writer.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with pytest.raises(RuntimeError,match='writer'): cache.generate(execution.audio_assets[0],config)
