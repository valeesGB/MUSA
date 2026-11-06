"""Record exact runtime identity and the frozen behavior used by each judge."""
from __future__ import annotations

import importlib.metadata
import platform
from pathlib import Path

from .contracts import RunConfig, digest, text_sha256
from .protocol import load_protocol, sha256_file

AUDIO_MODEL = 'Qwen/Qwen2-Audio-7B-Instruct'
AUDIO_REVISION = '0a095220c30b7b31434169c3086508ef3ea5bf0a'
TEXT_MODEL = 'Qwen/Qwen2.5-7B-Instruct'
TEXT_REVISION = 'a09a35458c702b33eeacc393d103063234e8bc28'


def build_config(family: str, protocol_dir: Path, *, device: str = 'cuda:0',
                 caption_generation: bool = False, repository: Path | None = None) -> RunConfig:
    repository = repository or Path(__file__).resolve().parents[3]
    p = load_protocol(protocol_dir)
    prompt_file = 'caption_prompt.txt' if caption_generation else 'prompt.txt'
    prompt = (protocol_dir / prompt_file).read_text()
    packages = {}
    for name in ('torch','transformers','accelerate','librosa','soundfile','numpy','pydantic','requests','soxr','lm-format-enforcer','interegular','torchvision','pillow','huggingface-hub','tokenizers'):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    source_files = sorted((repository / 'src/musa/judging').glob('*.py'))
    sources = {f.name: sha256_file(f) for f in source_files}
    lock = repository / 'requirements/judges.lock'
    if not lock.is_file():
        raise ValueError('tested judge package lock unavailable')
    env = dict(python=platform.python_version(), platform=platform.platform(), packages=packages,
               device=device, implementation_sha256=digest(sources), source_files=sources,
               package_lock_sha256=sha256_file(lock))
    audio = family == 'local_audio' or caption_generation
    model_id = AUDIO_MODEL if audio else TEXT_MODEL
    revision = AUDIO_REVISION if audio else TEXT_REVISION
    if family == 'hosted_audio':
        model_id = p.get('hosted_model', {}).get('model_id', 'gemini-3.8-flash')
        revision = p.get('hosted_model', {}).get('model_revision', model_id)
    local = p.get('local_model') if family == 'local_audio' and not caption_generation else None
    if local:
        model_id, revision = local['model_id'], local['model_revision']
        env.update(candidate_runtime=local['runtime'], gpu_devices=local['gpu_devices'],
            attention_implementation='sdpa', max_memory_per_gpu='40GiB',
            package_lock_sha256=sha256_file(repository / 'requirements' / local.get('package_lock','omni.lock')))
    if local and 'custom_code_sha256' in local:
        env['custom_code_sha256']=local['custom_code_sha256']
    decoding = dict(local['generation'] if local else p['preprocessing']['generation'])
    if caption_generation or family == 'hosted_audio':
        decoding.pop('format_enforcer', None)
    if family == 'hosted_audio' and 'hosted_model' in p:
        decoding['thinking_level'] = p['hosted_model']['thinking_level']
    return RunConfig(family=family, model_id=model_id, model_revision=revision,
        provider='google' if family == 'hosted_audio' else 'local',
        protocol_sha256=sha256_file(protocol_dir / 'protocol.json'),
        rubric_sha256=digest(p['dimensions']), prompt=prompt, prompt_sha256=text_sha256(prompt),
        preprocessing={'sample_rate':16000,'channels':'arithmetic_mean','duration_limit_seconds':30,
                       'long_input':'reject','resampler':'soxr_hq','normalization':False,'output':'WAV_FLOAT32'},
        decoding=decoding, environment=env, seed=p['seed'],
        timeout_seconds=float(local['timeout_seconds']) if local else 120.0, max_attempts=p['preprocessing']['max_attempts'], retry_backoff=[1.0,2.0])


def validate_runtime_config(config: RunConfig, protocol_dir: Path, *, device: str,
                            caption_generation: bool = False) -> None:
    """Reject stale source, environment or settings before cached inference work."""
    current = build_config(config.family, protocol_dir, device=device,
                           caption_generation=caption_generation)
    for name in type(current).model_fields:
        expected, recorded = getattr(current, name), getattr(config, name)
        if name == 'environment':
            # Hosted access evidence is additional account-specific configuration.
            if any(recorded.get(k) != v for k, v in expected.items()):
                raise ValueError('runtime environment changed')
        elif expected != recorded:
            raise ValueError(f'runtime configuration changed: {name}')
