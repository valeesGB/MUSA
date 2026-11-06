"""Versioned development-only Flamingo candidates; frozen Qwen bundles stay intact."""
from __future__ import annotations

import time
from pathlib import Path

from .configuration import build_config
from .local import LocalAudioAdapter
from .protocol import sha256_file
from .qwen_runtime import QwenRuntime

CANDIDATES = {
    'music-flamingo-2601': ('nvidia/music-flamingo-2601-hf', '6b5be086d52f65a1e204cb0faf70bf54e2741ecd', 'MusicFlamingoForConditionalGeneration'),
    'audio-flamingo-3': ('nvidia/audio-flamingo-3-hf', '7d4bae64ee29878af6504ae6f6bb3e40492838ad', 'AudioFlamingo3ForConditionalGeneration'),
}
VERSION = 'flamingo-development-v1'


def build_flamingo_config(candidate, protocol_dir, *, device='cuda:0'):
    config = build_config('local_audio', protocol_dir, device=device)
    model_id, revision, _ = CANDIDATES[candidate]
    config.model_id, config.model_revision = model_id, revision
    config.environment['candidate_version'] = VERSION
    config.environment['package_lock_sha256'] = sha256_file(Path(__file__).resolve().parents[3] / 'requirements/flamingo.lock')
    config.environment['attention_implementation'] = 'sdpa'
    return config


class FlamingoAdapter(LocalAudioAdapter):
    def __init__(self, candidate, runtime=None, device='cuda:0'):
        super().__init__(runtime, device)
        self.candidate = candidate
        self.model_identity = CANDIDATES[candidate][:2]

    def _create_runtime(self):
        return FlamingoRuntime(self.candidate, self.device)


class FlamingoRuntime(QwenRuntime):
    """Reuse strict greedy/grammar generation and telemetry, with native processors."""
    def __init__(self, candidate, device='cuda:0'):
        if not device.startswith('cuda:'):
            raise ValueError('explicit CUDA device required')
        self.model_id, self.revision, self.model_class = CANDIDATES[candidate]
        self.device = device
        self.model = self.processor = self.load_seconds = None
        self._load_reported = False
        self._enforcer_tokenizer_data = None

    def _format_tools(self):
        # LMFE 0.11.3's Transformers integration imports a removed v4 symbol.
        # Use its public core API with equivalent token decoding, without
        # monkey-patching Transformers or changing the frozen Qwen integration.
        from .flamingo_format import tokenizer_data, prefix_function
        return tokenizer_data, prefix_function

    def _load(self):
        if self.model is not None:
            return
        import torch
        import transformers
        start = time.monotonic()
        model = getattr(transformers, self.model_class).from_pretrained(
            self.model_id, revision=self.revision, local_files_only=True,
            trust_remote_code=False, dtype=torch.bfloat16, attn_implementation='sdpa',
        ).to(self.device).eval()
        processor = transformers.AutoProcessor.from_pretrained(
            self.model_id, revision=self.revision, local_files_only=True, trust_remote_code=False)
        torch.cuda.synchronize(self.device)
        self.model, self.processor = model, processor
        self.load_seconds = time.monotonic() - start

    def generate_audio(self, prompt, audio_paths, config, *, response_regex=None):
        import numpy as np
        import soundfile as sf
        # Validate before loading weights; never let a processor silently truncate.
        content = []
        for index, path in enumerate(audio_paths):
            audio, rate = sf.read(path, dtype='float32', always_2d=True)
            if rate != 16000 or audio.shape[1] != 1 or not 0 < len(audio) <= 480000 or not np.isfinite(audio).all():
                raise ValueError('expected verified mono 16 kHz <=30-second waveform')
            content.extend([{'type':'text', 'text':f'Audio candidate {index+1} in request order:'},
                            {'type':'audio', 'audio':audio[:, 0]}])
        content.append({'type':'text', 'text':prompt})
        self._load()
        inputs = self.processor.apply_chat_template(
            [{'role':'user', 'content':content}], tokenize=True,
            add_generation_prompt=True, return_dict=True, return_tensors='pt')
        inputs['input_features'] = inputs['input_features'].to(self.model.dtype)
        return self._generate(inputs, config, response_regex)
