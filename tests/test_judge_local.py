import hashlib
import json
from pathlib import Path

from musa.judging.contracts import AudioAsset,ExecutionInput,JudgeCandidate,JudgeQuery,JudgeRequest,RunConfig,text_sha256
from musa.judging.local import LocalAudioAdapter,MODEL_ID,MODEL_REVISION


def inputs(tmp_path):
    path=tmp_path/'opaque.wav';path.write_bytes(b'preprocessed fixture')
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    request=JudgeRequest(request_id='r1',presentation_id='p1',family='local_audio',mode='pointwise',query=JudgeQuery(text='warm bass'),candidates=[JudgeCandidate(candidate_id='opaque')])
    execution=ExecutionInput(request=request,audio_assets=[AudioAsset(candidate_id='opaque',source_audio_sha256='a'*64,processed_audio_sha256=sha,path=str(path),status='ready')])
    config=RunConfig(family='local_audio',model_id=MODEL_ID,model_revision=MODEL_REVISION,protocol_sha256='b'*64,rubric_sha256='c'*64,prompt='Frozen prompt',prompt_sha256=text_sha256('Frozen prompt'),preprocessing={},decoding={'do_sample':False,'max_new_tokens':768},environment={'implementation_sha256':'d'*64,'package_lock_sha256':'e'*64})
    rating={'status':'rated','score':4,'evidence':'Warm bass timbre.'}
    raw=json.dumps(dict(schema_version='1.0.0',request_id='r1',presentation_id='p1',family='local_audio',mode='pointwise',candidates=[dict(candidate_id='opaque',semantic_match=rating,musical_fit=rating,production_usability=rating)],status='ok',preference='not_applicable',error=None))
    return execution,config,raw


class Runtime:
    def __init__(self,raw,**usage):self.raw=raw;self.usage=usage;self.calls=[]
    def generate_audio(self,prompt,paths,config):
        self.calls.append((prompt,paths));return self.raw,self.usage


def test_valid_strict_json_and_blinded_prompt(tmp_path):
    execution,config,raw=inputs(tmp_path);runtime=Runtime(raw)
    result=LocalAudioAdapter(runtime).judge(execution,config)
    assert result.judgment.status=='ok' and result.raw_response==raw
    prompt,paths=runtime.calls[0]
    assert prompt.startswith('Frozen prompt\n\nINPUT JSON:')
    assert paths==[execution.audio_assets[0].path]
    assert execution.audio_assets[0].path not in prompt
    assert execution.audio_assets[0].source_audio_sha256 not in prompt
    assert 'system' not in json.loads(prompt.split('INPUT JSON:\n')[1])


def test_malformed_identity_score_fence_duplicate_preserve_raw(tmp_path):
    execution,config,raw=inputs(tmp_path)
    bads=[raw.replace('"score": 4','"score": true'),'```json\n'+raw+'\n```',raw.replace('"score": 4','"score": 9'),raw.replace('"request_id": "r1"','"request_id": "wrong"'),raw[:-1]+',"status":"ok"}']
    for bad in bads:
        result=LocalAudioAdapter(Runtime(bad)).judge(execution,config)
        assert result.judgment.error.code=='malformed_output'
        assert result.raw_response==bad
        assert all(c.semantic_match.score is None for c in result.judgment.candidates)


def test_input_failure_no_inference_and_timeout_explicit(tmp_path):
    execution,config,raw=inputs(tmp_path);runtime=Runtime(raw)
    Path(execution.audio_assets[0].path).write_bytes(b'changed')
    result=LocalAudioAdapter(runtime).judge(execution,config)
    assert result.judgment.error.code=='input_error' and not runtime.calls
    execution,config,raw=inputs(tmp_path)
    result=LocalAudioAdapter(Runtime(raw,timeout_exceeded=True)).judge(execution,config)
    assert result.judgment.error.code=='timeout' and result.judgment.error.retryable
    assert result.raw_response==raw


def test_resource_unavailable_is_explicit_pending(tmp_path):
    execution,config,raw=inputs(tmp_path)
    class Missing:
        def generate_audio(self,*args):raise FileNotFoundError('weights absent')
    class OOM:
        def generate_audio(self,*args):raise RuntimeError('CUDA out of memory')
    for runtime in (Missing(),OOM()):
        result=LocalAudioAdapter(runtime).judge(execution,config)
        assert result.judgment.error.code=='resource_unavailable'
        assert result.judgment.error.retryable is False
        assert result.usage['provider_attempted'] is False
