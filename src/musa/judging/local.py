"""Pinned local direct-audio adapter with strict, unmodified JSON responses."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .contracts import (AdapterResult, ExecutionInput, JudgeJudgment, RunConfig,
                        error_judgment, to_payload)

MODEL_ID = 'Qwen/Qwen2-Audio-7B-Instruct'
MODEL_REVISION = '0a095220c30b7b31434169c3086508ef3ea5bf0a'


def _reject_duplicate_keys(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


class LocalAudioAdapter:
    model_identity = (MODEL_ID, MODEL_REVISION)

    def _create_runtime(self):
        from .qwen_runtime import QwenRuntime
        return QwenRuntime(*self.model_identity, self.device)

    def __init__(self, runtime=None, device='cuda:0'):
        self.runtime = runtime
        self.device = device

    def parse_response(self, raw, request):
        json.loads(raw,object_pairs_hook=_reject_duplicate_keys)
        return JudgeJudgment.model_validate_json(raw).validate_for(request)

    def judge(self, execution: ExecutionInput, config: RunConfig) -> AdapterResult:
        request = execution.request
        if request.family != 'local_audio' or config.family != 'local_audio':
            return AdapterResult(judgment=error_judgment(request,'invalid_configuration','Local audio family required.'),usage={'provider_attempted':False})
        if (config.model_id, config.model_revision) != self.model_identity:
            return AdapterResult(judgment=error_judgment(request,'invalid_configuration','Unsupported local model identity.'),usage={'provider_attempted':False})
        # Revalidate models and allowlists even if a caller used model_construct.
        try:
            execution = ExecutionInput.model_validate_json(execution.model_dump_json())
            config = RunConfig.model_validate_json(config.model_dump_json())
            payload = to_payload(execution,config)
            paths = []
            for asset in execution.audio_assets:
                if asset.status != 'ready' or not asset.path:
                    raise ValueError('unavailable audio')
                path = Path(asset.path)
                if hashlib.sha256(path.read_bytes()).hexdigest() != asset.processed_audio_sha256:
                    raise ValueError('processed audio hash mismatch')
                paths.append(str(path))
        except (ValueError, OSError):
            return AdapterResult(judgment=error_judgment(request,'input_error','Invalid or unavailable verified input.'),usage={'provider_attempted':False})
        prompt = config.prompt + '\n\nINPUT JSON:\n' + json.dumps(payload['request'],ensure_ascii=False,sort_keys=True)
        try:
            if self.runtime is None:
                self.runtime = self._create_runtime()
            options={}
            if config.decoding.get('format_enforcer'):
                from .structured import judgment_pattern
                options['response_regex']=judgment_pattern(execution.request)
            raw, usage = self.runtime.generate_audio(prompt,paths,config,**options)
        except (ImportError, OSError) as exc:
            return AdapterResult(judgment=error_judgment(request,'resource_unavailable',type(exc).__name__),usage={'provider_attempted':False})
        except Exception as exc:
            unavailable = type(exc).__name__ == 'OutOfMemoryError' or (isinstance(exc,RuntimeError) and 'out of memory' in str(exc).lower())
            code = 'resource_unavailable' if unavailable else 'runtime_error'
            return AdapterResult(judgment=error_judgment(request,code,type(exc).__name__),usage={'provider_attempted':not unavailable})
        usage = dict(usage,provider_attempted=True)
        if usage.get('timeout_exceeded'):
            return AdapterResult(judgment=error_judgment(request,'timeout','Local generation exceeded its deadline.',retryable=True),raw_response=raw,usage=usage)
        try:
            # Reject ambiguous duplicate keys before strict model validation.
            judgment = self.parse_response(raw,request)
        except (ValueError,TypeError):
            return AdapterResult(judgment=error_judgment(request,'malformed_output','Response failed strict JSON or request validation.'),raw_response=raw,usage=usage)
        return AdapterResult(judgment=judgment,raw_response=raw,usage=usage)
