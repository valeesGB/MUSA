"""Free-only Gemini REST adapter. No implicit billing, provider or model fallback."""
from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
from typing import Mapping

import requests

from .contracts import AdapterResult, ExecutionInput, JudgeJudgment, RunConfig, to_payload, error_judgment

def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


MODEL = 'gemini-3.8-flash'
SUPPORTED_MODELS = {MODEL: 'low', 'gemini-3.5-flash-lite': 'minimal'}


def _error(execution, code, retryable=False, *, usage=None):
    return AdapterResult(judgment=error_judgment(execution.request, code, code, retryable),
                         usage=usage or {'provider_attempted': False})


class GeminiAdapter:
    """Inject transport/environ for offline tests; transport receives no disk paths."""
    def __init__(self, *, transport=None, environ: Mapping[str, str] | None = None):
        self.transport = requests if transport is None else transport
        self.environ = os.environ if environ is None else environ

    def _evidence(self, config):
        reference = config.environment.get('zero_charge_evidence_path')
        if not isinstance(reference, str):
            return None
        try:
            raw = Path(reference).read_bytes()
            evidence = json.loads(raw)
            if hashlib.sha256(raw).hexdigest() != config.environment.get('zero_charge_evidence_sha256'):
                return None
        except (OSError, ValueError, TypeError):
            return None
        expected = {'provider': 'google', 'model_id': config.model_id, 'model_revision': config.model_revision,
                    'project_id': config.environment.get('provider_project_id')}
        if not isinstance(evidence, dict) or not expected['project_id'] or any(evidence.get(k) != v for k,v in expected.items()):
            return None
        if evidence.get('verified') is not True or not evidence.get('verified_at') or not evidence.get('verification_reference'):
            return None
        if evidence.get('billing_disabled') is not True and evidence.get('enforceable_zero_charge_quota') is not True:
            return None
        # Never serialize arbitrary evidence, references, paths, project IDs or secrets.
        return {'evidence_sha256': hashlib.sha256(raw).hexdigest(), 'provider': 'google',
                'model_id': config.model_id, 'billing_disabled': evidence.get('billing_disabled') is True,
                'enforceable_zero_charge_quota': evidence.get('enforceable_zero_charge_quota') is True}

    def judge(self, execution: ExecutionInput, config: RunConfig) -> AdapterResult:
        if execution.request.family != 'hosted_audio' or config.family != 'hosted_audio' or config.provider != 'google' or config.model_id not in SUPPORTED_MODELS or config.model_revision != config.model_id:
            return _error(execution, 'unsupported_configuration')
        if config.decoding.get('do_sample') is not False or config.decoding.get('max_new_tokens') != 768:
            return _error(execution, 'unsupported_decoding')
        thinking_level = config.decoding.get('thinking_level', 'low')
        if thinking_level != SUPPORTED_MODELS[config.model_id]:
            return _error(execution, 'unsupported_decoding')
        credential = self.environ.get('GEMINI_API_KEY')
        if not credential or not credential.strip():
            return _error(execution, 'unavailable_credentials')
        evidence = self._evidence(config)
        if evidence is None:
            return _error(execution, 'zero_charge_unverified')
        payload = to_payload(execution, config)
        parts = [{'text': json.dumps(payload['request'], sort_keys=True)}]
        try:
            for asset in execution.audio_assets:
                if asset.status != 'ready':
                    return _error(execution, 'input_unavailable')
                raw = Path(asset.path).read_bytes()
                if hashlib.sha256(raw).hexdigest() != asset.processed_audio_sha256:
                    return _error(execution, 'input_hash_mismatch')
                parts.append({'text': 'candidate_id=' + asset.candidate_id})
                parts.append({'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(raw).decode('ascii')}})
        except OSError:
            return _error(execution, 'input_unavailable')
        generation = {'temperature': 0, 'maxOutputTokens': 768, 'responseMimeType': 'application/json',
                      'thinkingConfig': {'thinkingLevel': thinking_level}}
        body = {'systemInstruction': {'parts': [{'text': config.prompt}]},
                'contents': [{'role': 'user', 'parts': parts}], 'generationConfig': generation}
        usage = {'provider_attempted': True, 'zero_charge_evidence': evidence}
        try:
            response = self.transport.post(f'https://generativelanguage.googleapis.com/v1beta/models/{config.model_id}:generateContent', headers={'x-goog-api-key': credential, 'Content-Type': 'application/json'},
                                           json=body, timeout=config.timeout_seconds)
        except requests.Timeout:
            return _error(execution, 'timeout', True, usage=usage)
        except requests.ConnectionError:
            return _error(execution, 'connection', True, usage=usage)
        except requests.RequestException:
            return _error(execution, 'transport_error', usage=usage)
        usage['http_status'] = response.status_code
        if response.status_code != 200:
            code = 'rate_limit' if response.status_code == 429 else ('provider_5xx' if 500 <= response.status_code <= 599 else 'provider_http_error')
            return _error(execution, code, response.status_code == 429 or 500 <= response.status_code <= 599, usage=usage)
        text = None
        try:
            data = response.json()
            if isinstance(data.get('usageMetadata'), dict):
                usage['provider_usage'] = data['usageMetadata']
            usage['returned_model_version'] = data.get('modelVersion')
            candidates = data.get('candidates', [])
            if len(candidates) != 1 or candidates[0].get('finishReason') != 'STOP':
                return _error(execution, 'provider_incomplete', usage=usage)
            text = ''.join(p['text'] for p in candidates[0]['content']['parts'] if 'text' in p and not p.get('thought'))
            parsed = json.loads(text, object_pairs_hook=_unique_object)
            judgment = JudgeJudgment.model_validate(parsed).validate_for(execution.request)
        except (ValueError, KeyError, TypeError, AttributeError):
            failed = _error(execution, 'malformed_output', usage=usage)
            failed.raw_response = text
            return failed
        return AdapterResult(judgment=judgment, raw_response=text, usage=usage)
