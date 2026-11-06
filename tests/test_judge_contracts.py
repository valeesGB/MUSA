"""Adversarial validation and cache/blinding invariants for judge contracts."""
import json
from pathlib import Path

import pytest
from pydantic import ValidationError
from musa.judging.contracts import (
    AudioAsset, CaptionProvenance, ExecutionInput, JudgeJudgment, JudgeManifest,
    JudgeRequest, RunConfig, cache_key, text_sha256, to_payload,
)

H = 'a' * 64


def setup(family='local_audio', mode='pointwise'):
    ids = ['opaqueA'] if mode == 'pointwise' else ['opaqueA','opaqueB']
    request = JudgeRequest.model_validate(dict(request_id='requestA',presentation_id='presentationA',family=family,mode=mode,query={'text':'warm bass loop','role':'bass'},candidates=[{'candidate_id':i, **({'caption':'Warm bass plays.'} if family=='caption_text' else {})} for i in ids]))
    audio = [AudioAsset(candidate_id=i,source_audio_sha256=H,processed_audio_sha256=H,path='/private/music.wav',status='ready') for i in ids]
    captions = [CaptionProvenance(candidate_id=i,source_audio_sha256=H,caption_sha256=text_sha256('Warm bass plays.'),processed_audio_sha256=H,generation_model_id='captioner',generation_model_revision='revision',generation_prompt='Describe audio',generation_prompt_sha256=text_sha256('Describe audio'),preprocessing={},decoding={},environment={'implementation_sha256':H,'package_lock_sha256':H},seed=42) for i in ids] if family=='caption_text' else []
    execution = ExecutionInput(request=request,audio_assets=audio,captions=captions)
    config = RunConfig(family=family,model_id='judge',model_revision='revision',protocol_sha256=H,rubric_sha256=H,prompt='Judge audio',prompt_sha256=text_sha256('Judge audio'),preprocessing={'sr':16000},decoding={'do_sample':False},environment={'implementation_sha256':H,'package_lock_sha256':H},seed=42)
    return execution, config


def judgment(execution):
    request = execution.request
    rated = {'status':'rated','score':4,'evidence':'The bass matches.'}
    unsupported = {'status':'unsupported','score':None,'evidence':'Unavailable from caption.'}
    return JudgeJudgment.model_validate(dict(request_id=request.request_id,presentation_id=request.presentation_id,family=request.family,mode=request.mode,candidates=[dict(candidate_id=c.candidate_id,semantic_match=rated,musical_fit=unsupported if request.family=='caption_text' else rated,production_usability=unsupported if request.family=='caption_text' else rated) for c in request.candidates],status='ok',preference='not_applicable' if request.mode=='pointwise' else 'tie'))


@pytest.mark.parametrize('family',['local_audio','hosted_audio','caption_text'])
@pytest.mark.parametrize('mode',['pointwise','pairwise'])
def test_roundtrip_and_manifest(family,mode):
    execution, config = setup(family,mode)
    result = judgment(execution).validate_for(execution.request)
    manifest = JudgeManifest(execution=execution,config=config,cache_key=cache_key(execution,config),state='complete',attempts=[dict(attempt=1,status='ok',latency_seconds=0.5,judgment=result)])
    assert JudgeManifest.model_validate_json(manifest.model_dump_json()) == manifest
    payload = json.dumps(to_payload(execution,config))
    assert '/private' not in payload and 'implementation_sha256' not in payload


@pytest.mark.parametrize('value',[True,False,0,6,1.5,'4'])
def test_strict_scores(value):
    execution,_ = setup()
    data = judgment(execution).model_dump()
    data['candidates'][0]['semantic_match']['score'] = value
    with pytest.raises(ValidationError):
        JudgeJudgment.model_validate(data)


def test_wrong_item_and_order_rejected():
    execution,_ = setup(mode='pairwise')
    result = judgment(execution)
    data = result.model_dump()
    data['candidates'].reverse()
    with pytest.raises(ValueError,match='identity/order'):
        JudgeJudgment.model_validate(data).validate_for(execution.request)
    for field in ('request_id','presentation_id'):
        data = result.model_dump()
        data[field] = 'other'
        with pytest.raises(ValueError,match='mismatch'):
            JudgeJudgment.model_validate(data).validate_for(execution.request)


@pytest.mark.parametrize('field',['system','rank','retrieval_score','catalog_labels','catalog_tags','source_filename','canonical_sample_id'])
def test_leakage_fields_rejected(field):
    execution,_ = setup()
    for node in ('root','query','candidate'):
        data = execution.request.model_dump()
        target = data if node=='root' else data['query'] if node=='query' else data['candidates'][0]
        target[field]='secret'
        with pytest.raises(ValidationError):
            JudgeRequest.model_validate(data)


def test_cache_privacy_and_invalidation():
    execution,config = setup('caption_text')
    original=cache_key(execution,config)
    moved=execution.model_copy(deep=True)
    moved.audio_assets[0].path='/different/private.wav'
    assert cache_key(moved,config)==original
    assert to_payload(moved,config)==to_payload(execution,config)
    changes=[]
    for field,value in [('model_revision','other'),('seed',43),('timeout_seconds',121.0),('decoding',{'do_sample':True}),('preprocessing',{'sr':24000}),('environment',{'implementation_sha256':'b'*64,'package_lock_sha256':H})]:
        changes.append((execution,config.model_copy(update={field:value})))
    repeated=execution.model_copy(deep=True)
    repeated.request.presentation_id='repeat2'
    changes.append((repeated,config))
    changed_audio=execution.model_copy(deep=True)
    changed_audio.audio_assets[0].processed_audio_sha256='b'*64
    changes.append((changed_audio,config))
    changed_caption=execution.model_copy(deep=True)
    changed_caption.request.candidates[0].caption='Different caption.'
    changed_caption.captions[0].caption_sha256=text_sha256('Different caption.')
    changes.append((changed_caption,config))
    for e,c in changes:
        assert cache_key(e,c)!=original


def test_caption_capabilities_and_provenance():
    execution,_=setup('caption_text')
    data=judgment(execution).model_dump()
    data['candidates'][0]['musical_fit']={'status':'rated','score':5,'evidence':'Pretend evidence'}
    with pytest.raises(ValidationError): JudgeJudgment.model_validate(data)
    data=execution.model_dump()
    data['captions'][0]['caption_sha256']='b'*64
    with pytest.raises(ValidationError): ExecutionInput.model_validate(data)


def test_missing_input_and_error_without_scores():
    execution,config=setup()
    data=execution.model_dump()
    data['audio_assets'][0].update(path=None,source_audio_sha256=None,processed_audio_sha256=None,status='missing',error='missing file')
    assert ExecutionInput.model_validate(data).audio_assets[0].status=='missing'
    result=judgment(execution).model_dump()
    result.update(status='error',error={'code':'input_missing','message':'missing file','retryable':False})
    with pytest.raises(ValidationError): JudgeJudgment.model_validate(result)
    for c in result['candidates']:
        for name in ('semantic_match','musical_fit','production_usability'):
            c[name]={'status':'abstain','score':None,'evidence':'Input unavailable.'}
    error=JudgeJudgment.model_validate(result)
    manifest=JudgeManifest(execution=ExecutionInput.model_validate(data),config=config,cache_key=cache_key(ExecutionInput.model_validate(data),config),state='failed',attempts=[dict(attempt=1,status='error',latency_seconds=0.0,error=error.error,judgment=error)])
    assert len(manifest.attempts)==1


def test_inconsistent_attempts_and_manifest():
    execution,config=setup()
    base=dict(execution=execution,config=config,cache_key=cache_key(execution,config),state='complete',attempts=[])
    with pytest.raises(ValidationError): JudgeManifest(**base)
    base.update(state='pending',cache_key='b'*64)
    with pytest.raises(ValidationError): JudgeManifest(**base)


def test_registered_fixtures():
    root=Path(__file__).parent/'fixtures'/'judges'
    for path in root.glob('valid-*.json'):
        data=json.loads(path.read_text())
        JudgeManifest.model_validate(data)
    for path in root.glob('invalid-*.json'):
        with pytest.raises(ValidationError): JudgeManifest.model_validate_json(path.read_text())


def test_error_helper_and_pairwise_abstain_invariant():
    from musa.judging.contracts import error_judgment
    execution,_=setup('caption_text','pairwise')
    error=error_judgment(execution.request,'malformed','Invalid provider JSON')
    error.validate_for(execution.request)
    assert all(c.semantic_match.score is None for c in error.candidates)
    data=judgment(execution).model_dump()
    data['preference']='abstain'
    with pytest.raises(ValidationError): JudgeJudgment.model_validate(data)


def test_long_evidence_rejected():
    execution,_=setup()
    data=judgment(execution).model_dump()
    data['candidates'][0]['semantic_match']['evidence']='word '*21
    with pytest.raises(ValidationError): JudgeJudgment.model_validate(data)


def test_caption_verbosity_transform_provenance():
    execution,config=setup('caption_text')
    data=execution.model_dump()
    source=data['request']['candidates'][0]['caption']
    repeated=source+'\n'+source
    data['request']['candidates'][0]['caption']=repeated
    data['captions'][0].update(transformation='repeat_twice',source_caption=source,original_caption_sha256=text_sha256(source),caption_sha256=text_sha256(repeated))
    transformed=ExecutionInput.model_validate(data)
    assert cache_key(transformed,config)!=cache_key(execution,config)
    data['request']['candidates'][0]['caption']='Fabricated repetition.'
    with pytest.raises(ValidationError): ExecutionInput.model_validate(data)
