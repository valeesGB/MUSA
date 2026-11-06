"""Pinned native Qwen3-Omni text generation and explicit BF16 GPU sharding."""
from __future__ import annotations

import time
from pathlib import Path

from .contracts import text_sha256
from .local import LocalAudioAdapter

MODEL_ID = 'Qwen/Qwen3-Omni-30B-A3B-Thinking'
MODEL_REVISION = '2f443cfc4c54b14a815c0e2bb9a9d6cbcd9a748b'
OUTPUT_FORMAT = 'optional-native-think-then-strict-json-v1'
INSTRUCT_MODEL_ID = 'Qwen/Qwen3-Omni-30B-A3B-Instruct'
INSTRUCT_MODEL_REVISION = '26291f793822fb6be9555850f06dfe95f2d7e695'
INSTRUCT_DECODING = dict(do_sample=False,max_new_tokens=768,seed=20261106,
    output_format='strict-json-v1',format_enforcer='lm-format-enforcer-regex-v1')


def final_channel(raw: str) -> str:
    """Remove one native leading reasoning channel; never find/repair JSON substrings."""
    raw = raw.strip()
    if raw.startswith('<think>'):
        if raw.count('<think>') != 1 or raw.count('</think>') != 1:
            raise ValueError('incomplete or ambiguous native reasoning channel')
        _, raw = raw.split('</think>', 1)
        raw = raw.strip()
    # Strict judgment parsing, including any stray markup/fences, is the caller's job.
    return raw


class OmniAdapter(LocalAudioAdapter):
    model_identity = (MODEL_ID, MODEL_REVISION)

    def _create_runtime(self):
        return OmniRuntime()

    def parse_response(self, raw, request):
        return super().parse_response(final_channel(raw), request)


class OmniRuntime:
    model_identity = (MODEL_ID,MODEL_REVISION)
    enable_thinking = True
    expected_decoding = dict(do_sample=False,max_new_tokens=4096,seed=20261106,output_format=OUTPUT_FORMAT)

    def __init__(self):
        self.model = self.processor = None
        self.load_seconds = None
        self._load_reported = False
        self._enforcer_tokenizer_data = None

    def _load(self, config):
        if self.model is not None:
            return
        import torch
        from transformers import Qwen3OmniMoeForConditionalGeneration, Qwen3OmniMoeProcessor
        devices = config.environment['gpu_devices']
        if devices != [0, 1] or torch.cuda.device_count() < 2:
            raise OSError('two explicit CUDA devices required')
        for d in devices:
            if torch.cuda.mem_get_info(d)[0] < 40 * 1024**3:
                raise OSError('insufficient free GPU memory for pinned sharding policy')
        start = time.monotonic()
        processor = Qwen3OmniMoeProcessor.from_pretrained(
            self.model_identity[0], revision=self.model_identity[1], local_files_only=True, trust_remote_code=False)
        if processor.feature_extractor.sampling_rate != 16000:
            raise ValueError('unexpected native processor sample rate')
        model = Qwen3OmniMoeForConditionalGeneration.from_pretrained(
            self.model_identity[0], revision=self.model_identity[1], local_files_only=True, trust_remote_code=False,
            dtype=torch.bfloat16, attn_implementation='sdpa', device_map='balanced',
            max_memory={0: '40GiB', 1: '40GiB'},
        ).eval()
        if not self.enable_thinking:
            model.disable_talker()
        if model.has_talker:
            raise ValueError('Thinking checkpoint unexpectedly contains talker')
        locations = set(model.hf_device_map.values())
        if not locations.issubset({0, 1, 'cuda:0', 'cuda:1'}) or len(locations) != 2:
            raise OSError('explicit two-GPU policy forbids CPU/disk offload')
        for d in devices:
            torch.cuda.synchronize(d)
        self.model, self.processor = model, processor
        self.load_seconds = time.monotonic() - start

    def generate_audio(self, prompt, audio_paths, config, *, response_regex=None):
        import numpy as np
        import soundfile as sf
        import torch
        if (config.model_id, config.model_revision) != self.model_identity:
            raise ValueError('runtime/config identity mismatch')
        if config.environment.get('device') != 'cuda:0,1':
            raise ValueError('explicit two-GPU device identity required')
        if config.decoding != self.expected_decoding or config.seed != 20261106:
            raise ValueError('unsupported native generation configuration')
        if self.enable_thinking and response_regex is not None:
            raise ValueError('native Thinking profile does not constrain reasoning with a JSON grammar')
        if not self.enable_thinking and response_regex is None:
            raise ValueError('Instruct profile requires its bound response grammar')
        if len(audio_paths) not in (1, 2):
            raise ValueError('one or two complete candidate waveforms required')
        audios, content = [], []
        for i, path in enumerate(audio_paths):
            audio, rate = sf.read(Path(path), dtype='float32', always_2d=True)
            if rate != 16000 or audio.shape[1] != 1 or not 0 < len(audio) <= 480000 or not np.isfinite(audio).all():
                raise ValueError('expected verified mono 16 kHz <=30-second waveform')
            audios.append(audio[:,0])
            content.extend([{'type':'text','text':f'Audio candidate {i+1} in request order:'},
                            {'type':'audio','audio':f'opaque-audio-{i}'}])
        content.append({'type':'text','text':prompt})
        self._load(config)
        text = self.processor.apply_chat_template([{'role':'user','content':content}],
            add_generation_prompt=True, tokenize=False, enable_thinking=self.enable_thinking)
        inputs = self.processor(text=text, audio=audios, sampling_rate=16000,
            truncation=False, return_tensors='pt', padding=True)
        if inputs['feature_attention_mask'].shape[0] != len(audios):
            raise ValueError('native processor changed candidate audio count')
        inputs = inputs.to('cuda:0').to(torch.bfloat16)
        format_start=time.monotonic()
        options={}
        if response_regex is not None:
            from .structured import TokenizerSnapshot,build_tokenizer_data,build_prefix_constraint
            from lmformatenforcer import RegexParser
            if self._enforcer_tokenizer_data is None:
                size=self.model.thinker.get_output_embeddings().weight.shape[0]
                self._enforcer_tokenizer_data=build_tokenizer_data(
                    TokenizerSnapshot(self.processor.tokenizer),vocab_size=min(len(self.processor.tokenizer),size))
            options['thinker_prefix_allowed_tokens_fn']=build_prefix_constraint(
                self._enforcer_tokenizer_data,RegexParser(response_regex))
        format_setup_seconds=time.monotonic()-format_start
        torch.manual_seed(config.seed)
        torch.cuda.manual_seed_all(config.seed)
        for d in (0, 1):
            torch.cuda.synchronize(d)
            torch.cuda.reset_peak_memory_stats(d)
        start = time.monotonic()
        with torch.inference_mode():
            output = self.model.generate(**inputs, return_audio=False,
                thinker_do_sample=False, thinker_return_dict_in_generate=False,
                thinker_max_new_tokens=config.decoding['max_new_tokens'],
                thinker_max_time=config.timeout_seconds,**options)
        for d in (0, 1):
            torch.cuda.synchronize(d)
        elapsed = time.monotonic() - start
        tokens = output[:,inputs['input_ids'].shape[1]:]
        raw = self.processor.batch_decode(tokens, skip_special_tokens=True,
            clean_up_tokenization_spaces=False)[0]
        load = 0.0 if self._load_reported else self.load_seconds
        self._load_reported = True
        return raw, dict(provider_attempted=True, input_tokens=int(inputs['input_ids'].numel()),
            output_tokens=int(tokens.numel()), generation_seconds=elapsed, load_seconds=load,
            peak_vram_bytes={str(d):int(torch.cuda.max_memory_allocated(d)) for d in (0,1)},
            device_map={k:str(v) for k,v in self.model.hf_device_map.items()}, dtype='bfloat16',
            native_response_sha256=text_sha256(raw), format_setup_seconds=format_setup_seconds,
            timeout_exceeded=elapsed>config.timeout_seconds)


class InstructOmniRuntime(OmniRuntime):
    model_identity=(INSTRUCT_MODEL_ID,INSTRUCT_MODEL_REVISION)
    enable_thinking=False
    expected_decoding=INSTRUCT_DECODING


class InstructOmniAdapter(LocalAudioAdapter):
    model_identity=(INSTRUCT_MODEL_ID,INSTRUCT_MODEL_REVISION)

    def _create_runtime(self):return InstructOmniRuntime()
