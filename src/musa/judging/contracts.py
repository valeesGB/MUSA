"""Strict, blinded v1 judge contracts and behavior-bound cache identities."""
from __future__ import annotations

import hashlib
import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, model_validator
from musa.retrieval.contracts.models import Bounds, LFERBounds, Tempo, Key, Role

Family = Literal['local_audio', 'hosted_audio', 'caption_text']
Mode = Literal['pointwise', 'pairwise']
Sha256 = Annotated[str, Field(pattern=r'^[0-9a-f]{64}$')]
OpaqueID = Annotated[str, Field(pattern=r'^[a-zA-Z0-9_-]{1,96}$')]
Nonblank = Annotated[str, Field(min_length=1)]
Score = Annotated[int, Field(strict=True, ge=1, le=5)]


class Contract(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, allow_inf_nan=False)


def digest(value: JsonValue) -> str:
    """Canonical UTF-8 JSON SHA-256; reject nonfinite numbers."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def text_sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


class JudgeQuery(Contract):
    text: Nonblank
    language: Literal['en'] = 'en'
    role: Role | None = None
    bpm: Tempo | None = None
    key: Key | None = None
    lfer: LFERBounds | None = None
    spectral_centroid_hz: Bounds | None = None
    rms_mean: Bounds | None = None

    @model_validator(mode='after')
    def nonblank(self):
        if not self.text.strip():
            raise ValueError('blank query')
        return self


class JudgeCandidate(Contract):
    candidate_id: OpaqueID
    caption: Nonblank | None = None


class JudgeRequest(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    request_id: OpaqueID
    presentation_id: OpaqueID
    family: Family
    mode: Mode
    query: JudgeQuery
    candidates: list[JudgeCandidate] = Field(min_length=1, max_length=2)

    @model_validator(mode='after')
    def consistent(self):
        ids = [c.candidate_id for c in self.candidates]
        if len(ids) != (1 if self.mode == 'pointwise' else 2) or len(set(ids)) != len(ids):
            raise ValueError('wrong candidate count or duplicate opaque ID')
        if any((c.caption is not None) != (self.family == 'caption_text') for c in self.candidates):
            raise ValueError('caption required only for caption_text')
        return self


class RunConfig(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    family: Family
    model_id: Nonblank
    model_revision: Nonblank
    provider: Nonblank | None = None
    protocol_sha256: Sha256
    rubric_sha256: Sha256
    prompt: Nonblank
    prompt_sha256: Sha256
    preprocessing: dict[str, JsonValue]
    decoding: dict[str, JsonValue]
    environment: dict[str, JsonValue]
    seed: int | None = None
    timeout_seconds: Annotated[float, Field(gt=0)] = 120.0
    max_attempts: Annotated[int, Field(ge=1, le=3)] = 3
    retry_backoff: list[Annotated[float, Field(ge=0)]] = Field(default_factory=lambda: [1.0, 2.0])

    @model_validator(mode='after')
    def prompt_integrity(self):
        if text_sha256(self.prompt) != self.prompt_sha256:
            raise ValueError('prompt hash mismatch')
        if len(self.retry_backoff) < self.max_attempts - 1:
            raise ValueError('insufficient retry backoff')
        if not self.environment.get('implementation_sha256') or not self.environment.get('package_lock_sha256'):
            raise ValueError('implementation and package lock identities required')
        for k in ('implementation_sha256', 'package_lock_sha256'):
            v = self.environment[k]
            if not isinstance(v, str) or len(v) != 64 or any(c not in '0123456789abcdef' for c in v):
                raise ValueError('invalid environment digest')
        return self


class AudioAsset(Contract):
    candidate_id: OpaqueID
    source_audio_sha256: Sha256 | None
    processed_audio_sha256: Sha256 | None
    path: str | None
    status: Literal['ready', 'missing', 'error']
    error: str | None = None

    @model_validator(mode='after')
    def availability(self):
        if self.status == 'ready':
            if not self.path or not self.source_audio_sha256 or not self.processed_audio_sha256 or self.error is not None:
                raise ValueError('ready audio requires path and verified hashes')
        elif not self.error:
            raise ValueError('unavailable audio requires explicit reason')
        return self


class CaptionProvenance(Contract):
    candidate_id: OpaqueID
    source_audio_sha256: Sha256
    caption_sha256: Sha256
    processed_audio_sha256: Sha256
    transformation: Literal['identity', 'repeat_twice'] = 'identity'
    original_caption_sha256: Sha256 | None = None
    source_caption: str | None = None
    generation_model_id: Nonblank
    generation_model_revision: Nonblank
    generation_prompt: Nonblank
    generation_prompt_sha256: Sha256
    preprocessing: dict[str, JsonValue]
    decoding: dict[str, JsonValue]
    environment: dict[str, JsonValue]
    seed: int | None = None

    @model_validator(mode='after')
    def integrity(self):
        if self.transformation == 'repeat_twice':
            if not self.source_caption or self.original_caption_sha256 != text_sha256(self.source_caption):
                raise ValueError('derived caption requires original text and hash')
            if self.caption_sha256 != text_sha256(self.source_caption + '\n' + self.source_caption):
                raise ValueError('repeated caption hash mismatch')
        elif self.source_caption is not None or self.original_caption_sha256 is not None:
            raise ValueError('identity caption has no derived source')
        for key in ('implementation_sha256', 'package_lock_sha256'):
            value = self.environment.get(key)
            if not isinstance(value, str) or len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
                raise ValueError('caption environment digests required')
        if text_sha256(self.generation_prompt) != self.generation_prompt_sha256:
            raise ValueError('caption prompt hash mismatch')
        return self


class ExecutionInput(Contract):
    request: JudgeRequest
    audio_assets: list[AudioAsset]
    captions: list[CaptionProvenance] = Field(default_factory=list)

    @model_validator(mode='after')
    def correspondence(self):
        ids = [c.candidate_id for c in self.request.candidates]
        if [a.candidate_id for a in self.audio_assets] != ids:
            raise ValueError('audio identity/order mismatch')
        if self.request.family == 'caption_text':
            if [p.candidate_id for p in self.captions] != ids:
                raise ValueError('caption provenance identity/order mismatch')
            for c, a, p in zip(self.request.candidates, self.audio_assets, self.captions):
                if p.transformation == 'repeat_twice' and c.caption != p.source_caption + '\n' + p.source_caption:
                    raise ValueError('caption repetition mismatch')
                if text_sha256(c.caption) != p.caption_sha256 or a.source_audio_sha256 != p.source_audio_sha256 or a.processed_audio_sha256 != p.processed_audio_sha256:
                    raise ValueError('caption/source hash mismatch')
        elif self.captions:
            raise ValueError('direct audio has no caption provenance')
        return self


class DimensionRating(Contract):
    status: Literal['rated', 'abstain', 'unsupported']
    score: Score | None
    evidence: Nonblank

    @model_validator(mode='after')
    def consistency(self):
        if not self.evidence.strip() or len(self.evidence.split()) > 20:
            raise ValueError('evidence must contain 1..20 words')
        if (self.status == 'rated') != (self.score is not None):
            raise ValueError('rated iff numeric score supplied')
        return self


class CandidateRating(Contract):
    candidate_id: OpaqueID
    semantic_match: DimensionRating
    musical_fit: DimensionRating
    production_usability: DimensionRating


class JudgeError(Contract):
    code: Nonblank
    message: Nonblank
    retryable: bool = False


class JudgeJudgment(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    request_id: OpaqueID
    presentation_id: OpaqueID
    family: Family
    mode: Mode
    candidates: list[CandidateRating] = Field(min_length=1, max_length=2)
    status: Literal['ok', 'abstain', 'error']
    preference: Literal['first', 'second', 'tie', 'abstain', 'not_applicable']
    error: JudgeError | None = None

    @model_validator(mode='after')
    def consistency(self):
        ids = [c.candidate_id for c in self.candidates]
        if len(ids) != (1 if self.mode == 'pointwise' else 2) or len(set(ids)) != len(ids):
            raise ValueError('wrong rating count or repeated IDs')
        ratings = [getattr(c, n) for c in self.candidates for n in ('semantic_match','musical_fit','production_usability')]
        rated = any(r.status == 'rated' for r in ratings)
        if self.status == 'ok' and any(c.semantic_match.status != 'rated' for c in self.candidates):
            raise ValueError('ok requires semantic ratings for all candidates')
        if (self.status == 'ok') != rated:
            raise ValueError('ok requires a rating; abstain/error forbid ratings')
        if (self.status == 'error') != (self.error is not None):
            raise ValueError('error details required only for error status')
        if self.mode == 'pointwise' and self.preference != 'not_applicable':
            raise ValueError('pointwise preference must be not_applicable')
        if self.mode == 'pairwise' and ((self.status == 'ok' and self.preference not in ('first','second','tie')) or (self.status != 'ok' and self.preference != 'abstain')):
            raise ValueError('invalid pairwise preference')
        if self.family == 'caption_text' and any(getattr(c, n).status != 'unsupported' for c in self.candidates for n in ('musical_fit','production_usability')):
            raise ValueError('caption dimensions unsupported')
        return self

    def validate_for(self, request: JudgeRequest) -> JudgeJudgment:
        for field in ('request_id','presentation_id','family','mode'):
            if getattr(self,field) != getattr(request,field):
                raise ValueError(f'judgment {field} mismatch')
        if [c.candidate_id for c in self.candidates] != [c.candidate_id for c in request.candidates]:
            raise ValueError('judgment candidate identity/order mismatch')
        return self


class AdapterResult(Contract):
    judgment: JudgeJudgment
    raw_response: str | None = None
    raw_response_ref: str | None = None
    usage: dict[str, JsonValue] = Field(default_factory=dict)


class AttemptRecord(Contract):
    attempt: Annotated[int, Field(ge=1)]
    status: Literal['ok','error','interrupted']
    latency_seconds: Annotated[float, Field(ge=0)]
    usage: dict[str, JsonValue] = Field(default_factory=dict)
    error: JudgeError | None = None
    raw_response: str | None = None
    raw_response_ref: str | None = None
    judgment: JudgeJudgment | None = None

    @model_validator(mode='after')
    def consistency(self):
        if self.status == 'ok':
            if self.judgment is None or self.judgment.status == 'error' or self.error is not None:
                raise ValueError('successful attempt needs nonerror judgment')
        elif self.error is None or (self.judgment is not None and self.judgment.status != 'error'):
            raise ValueError('failed attempt requires explicit error without scores')
        return self


def cache_key(execution: ExecutionInput, config: RunConfig) -> str:
    if config.family != execution.request.family:
        raise ValueError('configuration family mismatch')
    assets = [{k:v for k,v in a.model_dump(mode='json').items() if k not in ('path','error')} for a in execution.audio_assets]
    return digest({'request':execution.request.model_dump(mode='json'), 'config':config.model_dump(mode='json'), 'audio_assets':assets, 'captions':[p.model_dump(mode='json') for p in execution.captions]})


def to_payload(execution: ExecutionInput, config: RunConfig) -> dict[str, JsonValue]:
    """Build provider-facing text/opaque references, never runtime locators or metadata.

    Adapters attach verified audio bytes in memory by the opaque candidate order.
    Do not pass ExecutionInput/model_dump directly to providers.
    """
    cache_key(execution, config)  # validates family binding
    return {'request':execution.request.model_dump(mode='json'), 'prompt':config.prompt, 'prompt_sha256':config.prompt_sha256, 'rubric_sha256':config.rubric_sha256, 'protocol_sha256':config.protocol_sha256}


class JudgeManifest(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    execution: ExecutionInput
    config: RunConfig
    cache_key: Sha256
    attempts: list[AttemptRecord] = Field(default_factory=list)
    state: Literal['pending','running','complete','failed']

    @model_validator(mode='after')
    def integrity(self):
        if cache_key(self.execution,self.config) != self.cache_key:
            raise ValueError('cache identity mismatch')
        if [a.attempt for a in self.attempts] != list(range(1,len(self.attempts)+1)):
            raise ValueError('attempt sequence must be contiguous')
        if len(self.attempts) > self.config.max_attempts:
            raise ValueError('attempt budget exceeded')
        for a in self.attempts:
            if a.judgment:
                a.judgment.validate_for(self.execution.request)
        if self.state == 'complete' and (not self.attempts or self.attempts[-1].status != 'ok'):
            raise ValueError('completion requires successful final attempt')
        if self.state == 'failed' and (not self.attempts or self.attempts[-1].status == 'ok'):
            raise ValueError('failure requires a failed attempt')
        return self


def error_judgment(request: JudgeRequest, code: str, message: str, retryable: bool = False) -> JudgeJudgment:
    """Build an explicit provider/input failure without fabricated scores."""
    absent = DimensionRating(status='abstain', score=None, evidence='Judgment unavailable due to error.')
    unsupported = DimensionRating(status='unsupported', score=None, evidence='Unavailable from caption input.')
    return JudgeJudgment(request_id=request.request_id, presentation_id=request.presentation_id, family=request.family, mode=request.mode, candidates=[CandidateRating(candidate_id=c.candidate_id, semantic_match=absent, musical_fit=unsupported if request.family == 'caption_text' else absent, production_usability=unsupported if request.family == 'caption_text' else absent) for c in request.candidates], status='error', preference='not_applicable' if request.mode == 'pointwise' else 'abstain', error=JudgeError(code=code,message=message,retryable=retryable))
