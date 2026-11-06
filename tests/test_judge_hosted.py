import hashlib
import json
from types import SimpleNamespace

import pytest
import requests

from musa.judging.contracts import ExecutionInput, RunConfig, text_sha256
from musa.judging.hosted import GeminiAdapter


@pytest.fixture
def inputs(tmp_path):
    audio = tmp_path / 'secret-source-filename.wav'
    audio.write_bytes(b'fake processed WAV for transport unit tests')
    h = hashlib.sha256(audio.read_bytes()).hexdigest()
    execution = ExecutionInput.model_validate({'request': {'request_id':'r1','presentation_id':'p1','family':'hosted_audio','mode':'pointwise','query':{'text':'warm bass'},'candidates':[{'candidate_id':'opaque1'}]}, 'audio_assets':[{'candidate_id':'opaque1','source_audio_sha256':h,'processed_audio_sha256':h,'path':str(audio),'status':'ready'}]})
    evidence = tmp_path / 'evidence.json'
    evidence.write_text(json.dumps({'provider':'google','model_id':'gemini-3.8-flash','model_revision':'gemini-3.8-flash','project_id':'private-project','verified':True,'verified_at':'2026-11-06','verification_reference':'reviewed offline','billing_disabled':True}))
    config = RunConfig.model_validate({'family':'hosted_audio','model_id':'gemini-3.8-flash','model_revision':'gemini-3.8-flash','provider':'google','protocol_sha256':'a'*64,'rubric_sha256':'b'*64,'prompt':'frozen prompt','prompt_sha256':text_sha256('frozen prompt'),'preprocessing':{},'decoding':{'do_sample':False,'max_new_tokens':768},'environment':{'implementation_sha256':'c'*64,'package_lock_sha256':'d'*64,'provider_project_id':'private-project','zero_charge_evidence_path':str(evidence),'zero_charge_evidence_sha256':hashlib.sha256(evidence.read_bytes()).hexdigest()}})
    return execution, config, evidence


class HTTP:
    def __init__(self, status=200, error=None, malformed=False):
        self.calls=[]; self.status=status; self.error=error; self.malformed=malformed
    def post(self, url, **kwargs):
        self.calls.append((url,kwargs))
        if self.error:
            raise self.error
        req=json.loads(kwargs['json']['contents'][0]['parts'][0]['text'])
        rating={'status':'rated','score':4,'evidence':'Audible warm bass'}
        result={k:req[k] for k in ('schema_version','request_id','presentation_id','family','mode')}
        result.update(status='ok',preference='not_applicable',error=None,candidates=[{'candidate_id':'opaque1',**{n:rating for n in ('semantic_match','musical_fit','production_usability')}}])
        data={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':'bad' if self.malformed else json.dumps(result)}]}}],'modelVersion':'gemini-3.8-flash-provider-revision','usageMetadata':{'promptTokenCount':100}}
        return SimpleNamespace(status_code=self.status,json=lambda:data)


def test_missing_credentials_never_calls(inputs):
    execution,config,_=inputs; http=HTTP()
    result=GeminiAdapter(transport=http,environ={}).judge(execution,config)
    assert result.judgment.error.code=='unavailable_credentials'
    assert result.usage['provider_attempted'] is False
    assert not http.calls


@pytest.mark.parametrize('mutation',['missing_hash','changed','wrong_project','no_enforcement'])
def test_unverified_charge_gate_never_calls(inputs,mutation):
    execution,config,path=inputs
    data=json.loads(path.read_text())
    if mutation=='missing_hash':
        config.environment.pop('zero_charge_evidence_sha256')
    elif mutation=='changed':
        path.write_text(path.read_text()+' ')
    else:
        data['project_id']='wrong' if mutation=='wrong_project' else data['project_id']
        data['billing_disabled']=mutation!='no_enforcement'
        path.write_text(json.dumps(data))
        config.environment['zero_charge_evidence_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    http=HTTP(); result=GeminiAdapter(transport=http,environ={'GEMINI_API_KEY':'test-secret'}).judge(execution,config)
    assert result.judgment.error.code=='zero_charge_unverified'
    assert not http.calls


def test_fake_transport_success_blinding_and_provenance(inputs):
    execution,config,_=inputs; http=HTTP()
    result=GeminiAdapter(transport=http,environ={'GEMINI_API_KEY':'test-secret'}).judge(execution,config)
    assert result.judgment.status=='ok'
    assert result.usage['returned_model_version']=='gemini-3.8-flash-provider-revision'
    body=json.dumps(http.calls[0][1]['json'])
    assert 'secret-source-filename' not in body and 'private-project' not in body
    assert 'test-secret' not in result.model_dump_json()
    assert http.calls[0][1]['json']['generationConfig']['maxOutputTokens']==768


@pytest.mark.parametrize('status,retryable',[(429,True),(500,True),(503,True),(400,False),(401,False),(403,False)])
def test_http_error_retry_classification(inputs,status,retryable):
    execution,config,_=inputs; result=GeminiAdapter(transport=HTTP(status),environ={'GEMINI_API_KEY':'fake'}).judge(execution,config)
    assert result.judgment.error.retryable is retryable


@pytest.mark.parametrize('error',[requests.Timeout('secret'),requests.ConnectionError('secret')])
def test_transient_exception_sanitized(inputs,error):
    execution,config,_=inputs; result=GeminiAdapter(transport=HTTP(error=error),environ={'GEMINI_API_KEY':'fake'}).judge(execution,config)
    assert result.judgment.error.retryable
    assert 'secret' not in result.model_dump_json()


def test_malformed_output_no_retry(inputs):
    execution,config,_=inputs; result=GeminiAdapter(transport=HTTP(malformed=True),environ={'GEMINI_API_KEY':'fake'}).judge(execution,config)
    assert result.judgment.error.code=='malformed_output'
    assert result.judgment.error.retryable is False
    assert result.raw_response == 'bad'


def test_ambiguous_duplicate_keys_rejected(inputs):
    execution,config,_=inputs
    class DuplicateHTTP(HTTP):
        def post(self,*args,**kwargs):
            response=super().post(*args,**kwargs)
            data=response.json()
            text=data['candidates'][0]['content']['parts'][0]['text']
            data['candidates'][0]['content']['parts'][0]['text']=text.replace('"status": "ok"','"status": "error", "status": "ok"')
            return SimpleNamespace(status_code=200,json=lambda:data)
    result=GeminiAdapter(transport=DuplicateHTTP(),environ={'GEMINI_API_KEY':'fake'}).judge(execution,config)
    assert result.judgment.error.code=='malformed_output' and result.raw_response


def replacement_config(config, path):
    data = json.loads(path.read_text())
    data['model_id'] = data['model_revision'] = 'gemini-3.5-flash-lite'
    path.write_text(json.dumps(data))
    config.model_id = config.model_revision = data['model_id']
    config.decoding['thinking_level'] = 'minimal'
    config.environment['zero_charge_evidence_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()


def test_v12_explicit_endpoint_thinking_and_model_bound_evidence(inputs):
    execution, config, path = inputs
    config.model_id = config.model_revision = 'gemini-3.5-flash-lite'
    config.decoding['thinking_level'] = 'minimal'
    http = HTTP()
    adapter = GeminiAdapter(transport=http, environ={'GEMINI_API_KEY':'fake'})
    assert adapter.judge(execution, config).judgment.error.code == 'zero_charge_unverified'
    assert not http.calls
    replacement_config(config, path)
    result = adapter.judge(execution, config)
    assert result.judgment.status == 'ok'
    assert http.calls[0][0].endswith('/gemini-3.5-flash-lite:generateContent')
    assert http.calls[0][1]['json']['generationConfig']['thinkingConfig'] == {'thinkingLevel':'minimal'}
    assert result.usage['zero_charge_evidence']['model_id'] == config.model_id


@pytest.mark.parametrize('mutation', ['revision', 'thinking', 'unknown_model'])
def test_v12_rejects_unbound_settings_without_calls(inputs, mutation):
    execution, config, path = inputs
    replacement_config(config, path)
    if mutation == 'revision': config.model_revision = 'unreviewed-version'
    elif mutation == 'thinking': config.decoding['thinking_level'] = 'low'
    else: config.model_id = config.model_revision = 'automatic-fallback'
    http = HTTP()
    result = GeminiAdapter(transport=http, environ={'GEMINI_API_KEY':'fake'}).judge(execution, config)
    assert result.judgment.status == 'error'
    assert not http.calls
