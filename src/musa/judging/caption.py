"""Query-independent cached captions and strict caption-only judging."""
from __future__ import annotations
import hashlib
import fcntl
import json
from pathlib import Path
import time
from .contracts import (AdapterResult,AudioAsset,CaptionProvenance,ExecutionInput,JudgeJudgment,RunConfig,digest,error_judgment,text_sha256,to_payload)


class TextCaptionAdapter:
    def __init__(self,runtime):
        self.runtime=runtime

    def judge(self,execution: ExecutionInput,config: RunConfig) -> AdapterResult:
        if execution.request.family!='caption_text' or config.family!='caption_text':
            raise ValueError('caption adapter requires caption_text')
        payload=to_payload(execution,config)
        prompt=config.prompt+'\n\nINPUT JSON:\n'+json.dumps(payload['request'],ensure_ascii=False,sort_keys=True)
        options={}
        if config.decoding.get('format_enforcer'):
            from .structured import judgment_pattern
            options['response_regex']=judgment_pattern(execution.request)
        raw,usage=self.runtime.generate_text(prompt,config,**options)
        if usage.get('timeout_exceeded'):
            return AdapterResult(judgment=error_judgment(execution.request,'timeout','Generation exceeded configured time',True),raw_response=raw,usage=usage)
        try:
            def unique_pairs(pairs):
                result={}
                for key,value in pairs:
                    if key in result:
                        raise ValueError('duplicate JSON object key')
                    result[key]=value
                return result
            result=JudgeJudgment.model_validate(json.loads(raw,object_pairs_hook=unique_pairs)).validate_for(execution.request)
        except (ValueError,TypeError):
            result=error_judgment(execution.request,'malformed_response','Provider returned invalid judgment JSON')
        return AdapterResult(judgment=result,raw_response=raw,usage=usage)


class CaptionCache:
    """One durable, integrity-checked caption per behavior/audio identity.

    Caller serializes writers. A durable interrupted reservation is retained rather
    than silently repeating a killed generation; explicitly retry on a new attempt.
    """
    def __init__(self,directory: Path,runtime):
        self.directory=Path(directory)
        self.runtime=runtime

    def generate(self,asset: AudioAsset,config: RunConfig,*,retry_interrupted=False):
        self.directory.mkdir(parents=True,exist_ok=True)
        with (self.directory/'.writer.lock').open('a') as lock:
            try:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise RuntimeError('caption cache already has a writer') from exc
            try:
                return self._generate_locked(asset,config,retry_interrupted=retry_interrupted)
            finally:
                fcntl.flock(lock,fcntl.LOCK_UN)

    def _generate_locked(self,asset,config,*,retry_interrupted):
        from .runner import atomic_json
        if asset.status!='ready' or not asset.path:
            raise ValueError('caption input unavailable')
        if hashlib.sha256(Path(asset.path).read_bytes()).hexdigest()!=asset.processed_audio_sha256:
            raise ValueError('caption input hash mismatch')
        identity={'source_audio_sha256':asset.source_audio_sha256,'processed_audio_sha256':asset.processed_audio_sha256,'config':config.model_dump(mode='json')}
        key=digest(identity)
        path=self.directory/f'{key}.json'
        prior=None
        if path.exists():
            envelope=json.loads(path.read_text())
            if set(envelope)!={'sha256','record'} or digest(envelope['record'])!=envelope['sha256']:
                raise ValueError('corrupt caption cache envelope')
            prior=envelope['record']
            if prior['identity']!=identity:
                raise ValueError('stale caption identity')
            if prior['state']=='complete':
                provenance=CaptionProvenance.model_validate(prior['provenance'])
                if text_sha256(prior['caption'])!=provenance.caption_sha256:
                    raise ValueError('corrupt caption bytes')
                # Candidate IDs are presentation-local; cached caption generation is audio-local.
                provenance=provenance.model_copy(update={'candidate_id':asset.candidate_id})
                return prior['caption'],provenance,prior['usage']
            if len(prior.get('attempts',[]))>=config.max_attempts:
                raise RuntimeError('caption attempt budget exhausted')
            if not retry_interrupted:
                raise RuntimeError('caption attempt interrupted/failed; explicit retry required')
        record={'identity':identity,'state':'interrupted','attempts':([] if prior is None else prior.get('attempts',[])) + [{'state':'interrupted'}]}
        atomic_json(path,{'sha256':digest(record),'record':record})
        start=time.monotonic()
        caption=None
        usage={}
        try:
            caption,usage=self.runtime.generate_audio(config.prompt,[asset.path],config)
            if usage.get('timeout_exceeded'):
                raise TimeoutError('caption generation exceeded configured time')
            if not caption.strip():
                raise ValueError('empty generated caption')
            provenance=CaptionProvenance(candidate_id=asset.candidate_id,source_audio_sha256=asset.source_audio_sha256,processed_audio_sha256=asset.processed_audio_sha256,caption_sha256=text_sha256(caption),generation_model_id=config.model_id,generation_model_revision=config.model_revision,generation_prompt=config.prompt,generation_prompt_sha256=config.prompt_sha256,preprocessing=config.preprocessing,decoding=config.decoding,environment=config.environment,seed=config.seed)
            record.update(state='complete',caption=caption,provenance=provenance.model_dump(mode='json'),usage=usage)
            record['attempts'][-1]={'state':'complete','elapsed_seconds':time.monotonic()-start,'usage':usage}
            atomic_json(path,{'sha256':digest(record),'record':record})
            return caption,provenance,usage
        except Exception as exc:
            record['state']='failed'
            record['attempts'][-1]={'state':'failed','error':type(exc).__name__,'elapsed_seconds':time.monotonic()-start,'usage':usage,'raw_response':caption}
            atomic_json(path,{'sha256':digest(record),'record':record})
            raise
