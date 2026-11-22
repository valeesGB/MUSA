"""Provider-agnostic OpenAI-compatible HTTP backend and offline mock backend."""
from __future__ import annotations

from collections.abc import Callable, Sequence
import json
import os
from typing import Any, Protocol, runtime_checkable

import requests

DEFAULT_OPENAI_BASE_URL = 'https://api.openai.com/v1'


@runtime_checkable
class PlannerBackend(Protocol):
    """Minimal protocol for structured JSON completion backends."""

    backend_name: str
    model_name: str

    def complete_json(
        self,
        messages: list[dict[str, str]],
        json_schema: dict[str, Any],
    ) -> str:
        """Return raw JSON text conforming to json_schema."""


class OpenAICompatibleBackend:
    """HTTP client for OpenAI-compatible /chat/completions endpoints using requests.

    Compatible with OpenAI, Google Gemini OpenAI-compat, OpenRouter, vLLM, LM Studio,
    and Ollama without requiring provider-specific SDKs. Never logs or exposes API keys.
    """

    backend_name: str = 'openai_compatible'

    def __init__(
        self,
        *,
        model: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
        temperature: float = 0.0,
        timeout_sec: float = 60.0,
        use_json_schema: bool = False,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        resolved_model = (model if model is not None else os.environ.get('MUSA_LLM_MODEL', '')).strip()
        if not resolved_model:
            raise ValueError('LLM model is required; pass model=... or set MUSA_LLM_MODEL')
        resolved_url = (
            base_url if base_url is not None else os.environ.get('MUSA_LLM_BASE_URL', DEFAULT_OPENAI_BASE_URL)
        ).strip().rstrip('/')
        if not resolved_url:
            raise ValueError('base_url must be non-empty')
        resolved_key = api_key if api_key is not None else os.environ.get('MUSA_LLM_API_KEY')
        if resolved_key is not None:
            resolved_key = resolved_key.strip() or None
        if timeout_sec <= 0:
            raise ValueError('timeout_sec must be > 0')

        self.model_name = resolved_model
        self.base_url = resolved_url
        self._api_key = resolved_key
        self.temperature = float(temperature)
        self.timeout_sec = float(timeout_sec)
        self.use_json_schema = bool(use_json_schema)
        self._extra_headers = dict(extra_headers or {})

    def __repr__(self) -> str:
        key_state = '<redacted>' if self._api_key else None
        return (
            f'OpenAICompatibleBackend(base_url={self.base_url!r}, '
            f'model_name={self.model_name!r}, api_key={key_state!r}, '
            f'temperature={self.temperature!r})'
        )

    def _scrub(self, text: str) -> str:
        if self._api_key:
            return text.replace(self._api_key, '<redacted>')
        return text

    def complete_json(
        self,
        messages: list[dict[str, str]],
        json_schema: dict[str, Any],
    ) -> str:
        url = f'{self.base_url}/chat/completions'
        headers = {'Content-Type': 'application/json', **self._extra_headers}
        if self._api_key:
            headers['Authorization'] = f'Bearer {self._api_key}'

        if self.use_json_schema:
            response_format: dict[str, Any] = {
                'type': 'json_schema',
                'json_schema': {
                    'name': 'ArrangementPlan',
                    'schema': json_schema,
                },
            }
        else:
            response_format = {'type': 'json_object'}

        payload = {
            'model': self.model_name,
            'messages': messages,
            'temperature': self.temperature,
            'response_format': response_format,
        }
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout_sec)
        except requests.RequestException as exc:
            raise RuntimeError(self._scrub(f'LLM HTTP request failed: {exc}')) from None

        if resp.status_code >= 400:
            body_preview = self._scrub(resp.text[:400])
            raise RuntimeError(f'LLM HTTP error {resp.status_code}: {body_preview}')

        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError(self._scrub(f'LLM response is not valid JSON: {exc}')) from None

        try:
            content = data['choices'][0]['message']['content']
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f'Unexpected chat completion payload shape: {exc}') from None

        if isinstance(content, list):
            parts = [
                part.get('text', '')
                for part in content
                if isinstance(part, dict) and part.get('type') in (None, 'text', 'output_text')
            ]
            content = ''.join(parts)
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError('LLM returned empty message content')
        return content


class MockPlannerBackend:
    """Deterministic offline backend for tests, dry-runs, and reproducible demos."""

    backend_name: str = 'mock'

    def __init__(
        self,
        responses: str | dict[str, Any] | Sequence[str | dict[str, Any]] | Callable[[list[dict[str, str]], dict[str, Any]], str | dict[str, Any]],
        *,
        model_name: str = 'mock-planner-v1',
    ) -> None:
        self.model_name = model_name
        self.calls: list[list[dict[str, str]]] = []
        if callable(responses):
            self._callable = responses
            self._queue: list[str | dict[str, Any]] = []
        elif isinstance(responses, (str, dict)):
            self._callable = None
            self._queue = [responses]
        else:
            self._callable = None
            self._queue = list(responses)
            if not self._queue:
                raise ValueError('responses sequence must be non-empty')
        self._cursor = 0

    def complete_json(
        self,
        messages: list[dict[str, str]],
        json_schema: dict[str, Any],
    ) -> str:
        snapshot = [dict(m) for m in messages]
        self.calls.append(snapshot)
        if self._callable is not None:
            result = self._callable(snapshot, json_schema)
        else:
            idx = min(self._cursor, len(self._queue) - 1)
            result = self._queue[idx]
            self._cursor += 1
        if isinstance(result, str):
            return result
        return json.dumps(result, allow_nan=False)
