"""Audited pinned MOSS-Music Instruct runtime with native separate-audio spans."""
from __future__ import annotations

import time
from pathlib import Path

from .local import LocalAudioAdapter
from .protocol import sha256_file
from .structured import FORMAT, TokenizerSnapshot

MODEL_ID='OpenMOSS-Team/MOSS-Music-8B-Instruct'
MODEL_REVISION='fce7f8304e96cc2d3398b8106456cbb2ecec3139'
SOURCE_REVISION='ad107c7ddaa06de168a0dfbc18d3e1e6a40c0e5e'
CODE_HASHES={
 'src/__init__.py':'30ebbe136a3e8ce365c84b0119a9ee362b0d2dc2abe7361913dcdb13fdc77bf6',
 'src/modeling_moss_music.py':'384a0ac5c27a8ef27b722b88a829954ebf9524f5b2dcc05557fc5c38ffda345e',
 'src/processing_moss_music.py':'c46df20dff4c4e93490fd12fe44f5ec817b241713a1d53386c3a897ffa9262c2',
 'src/configuration_moss_music.py':'36a11dfefd8c84f8ea12bad493aec0032b234d798d83f9c0c438c9c3954847a9',
}
DECODING={'do_sample':False,'max_new_tokens':768,'seed':20261106,
          'output_format':'strict-json-v1','enable_thinking':False}
STRUCTURED_DECODING=dict(DECODING,format_enforcer=FORMAT)


def verified_snapshot():
    from huggingface_hub import snapshot_download
    root=Path(snapshot_download(MODEL_ID,revision=MODEL_REVISION,local_files_only=True))
    return root


def verify_source(root):
    for name,expected in CODE_HASHES.items():
        if sha256_file(root/name)!=expected:
            raise ValueError('audited upstream native code hash mismatch')


def source_root():
    """Resolve only the reviewed upstream src package, never the HF minimal shim."""
    import importlib
    import sys
    root=Path(__file__).resolve().parents[3]/'output/judges/open-audio-candidates/review/OpenMOSS--MOSS-Music--main'
    verify_source(root)
    if str(root) not in sys.path:sys.path.insert(0,str(root))
    existing=sys.modules.get('src')
    if existing and (not getattr(existing,'__file__',None) or Path(existing.__file__).resolve()!=(root/'src/__init__.py').resolve()):
        raise ValueError('upstream src package identity conflict')
    importlib.import_module('src')
    return root


def load_processor():
    """Use the official inference imports with reviewed, pinned upstream code."""
    import importlib
    root=verified_snapshot();source_root()
    cls=importlib.import_module('src.processing_moss_music').MossMusicProcessor
    p=cls.from_pretrained(root,local_files_only=True,enable_time_marker=True)
    if p.config.mel_sr!=16000:raise ValueError('unexpected native MOSS sample rate')
    return root,p


def native_prompt(tokenizer,prompt,count):
    if count not in (1,2):raise ValueError('one or two audio inputs required')
    body=''.join(f'Audio candidate {i+1} in request order:\n<|audio_bos|><|AUDIO|><|audio_eos|>\n' for i in range(count))
    return tokenizer.apply_chat_template([{'role':'system','content':'You are a helpful assistant.'},
        {'role':'user','content':body+prompt}],tokenize=False,add_generation_prompt=True,
        enable_thinking=False)


class MossAdapter(LocalAudioAdapter):
    model_identity=(MODEL_ID,MODEL_REVISION)

    def _create_runtime(self):return MossRuntime(self.device)


class MossRuntime:
    def __init__(self,device='cuda:0'):
        if device not in ('cuda:0','cuda:1'):raise ValueError('explicit GPU 0 or 1 required')
        self.device=device
        self.device_index=int(device.split(':')[1])
        self.model=self.processor=None
        self.load_seconds=None
        self._load_reported=False
        self._enforcer_tokenizer_data=None

    def _generation_options(self,config,response_regex):
        """Constrain tokens during generation; never repair model output."""
        if config.decoding == DECODING:
            if response_regex is not None:raise ValueError('unconfigured response grammar')
            return {}
        if config.decoding != STRUCTURED_DECODING or response_regex is None:
            raise ValueError('structured profile requires the bound response grammar')
        from lmformatenforcer import RegexParser
        from lmformatenforcer.integrations.transformers import (
            build_token_enforcer_tokenizer_data,build_transformers_prefix_allowed_tokens_fn)
        if self._enforcer_tokenizer_data is None:
            size=self.model.get_output_embeddings().weight.shape[0]
            self._enforcer_tokenizer_data=build_token_enforcer_tokenizer_data(
                TokenizerSnapshot(self.processor.tokenizer),vocab_size=min(len(self.processor.tokenizer),size))
        return {'prefix_allowed_tokens_fn':build_transformers_prefix_allowed_tokens_fn(
            self._enforcer_tokenizer_data,RegexParser(response_regex))}

    def _load(self):
        if self.model is not None:return
        import torch
        import importlib
        if not torch.cuda.is_available() or torch.cuda.device_count()<=self.device_index or torch.cuda.mem_get_info(self.device_index)[0]<40*1024**3:
            raise OSError('selected GPU with 40 GiB free required')
        torch.cuda.set_device(self.device_index)
        start=time.monotonic()
        root,processor=load_processor()
        cls=importlib.import_module('src.modeling_moss_music').MossMusicModel
        model,loading=cls.from_pretrained(root,local_files_only=True,
            trust_remote_code=False,torch_dtype=torch.bfloat16,attn_implementation='sdpa',
            device_map={'':self.device},output_loading_info=True)
        if any(loading.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')):
            raise ValueError('native checkpoint does not exactly initialize model parameters')
        model.eval()
        if any(p.device.type!='cuda' or p.device.index!=self.device_index for p in model.parameters()):
            raise OSError('native profile forbids CPU/disk offload')
        torch.cuda.synchronize(self.device_index)
        self.model,self.processor=model,processor
        self.load_seconds=time.monotonic()-start

    def generate_audio(self,prompt,audio_paths,config,*,response_regex=None):
        import numpy as np
        import soundfile as sf
        import torch
        if (config.model_id,config.model_revision)!=(MODEL_ID,MODEL_REVISION):
            raise ValueError('runtime/config identity mismatch')
        if config.environment.get('device')!=self.device or config.environment.get('gpu_devices')!=[self.device_index] or config.environment.get('custom_code_sha256')!=CODE_HASHES:
            raise ValueError('native resource/code identity mismatch')
        if config.decoding not in (DECODING,STRUCTURED_DECODING) or config.seed!=20261106:
            raise ValueError('unsupported native generation configuration')
        if bool(config.decoding.get('format_enforcer')) != (response_regex is not None):
            raise ValueError('response grammar/configuration mismatch')
        if len(audio_paths) not in (1,2):raise ValueError('one or two complete audio candidates required')
        audios=[]
        for path in audio_paths:
            audio,rate=sf.read(Path(path),dtype='float32',always_2d=True)
            if rate!=16000 or audio.shape[1]!=1 or not 0<len(audio)<=480000 or not np.isfinite(audio).all():
                raise ValueError('expected verified mono 16 kHz <=30-second waveform')
            audios.append(audio[:,0])
        self._load()
        text=native_prompt(self.processor.tokenizer,prompt,len(audios))
        inputs=self.processor(text=text,audios=audios,return_tensors='pt')
        if inputs['audio_data'].shape[0]!=len(audios):
            raise ValueError('native processor changed candidate audio count')
        inputs=inputs.to(self.device)
        inputs['audio_data']=inputs['audio_data'].to(torch.bfloat16)
        inputs['audio_input_mask']=inputs['input_ids']==self.processor.audio_token_id
        format_start=time.monotonic()
        generation_options=self._generation_options(config,response_regex)
        format_setup_seconds=time.monotonic()-format_start
        torch.manual_seed(config.seed);torch.cuda.manual_seed_all(config.seed)
        torch.cuda.synchronize(self.device_index);torch.cuda.reset_peak_memory_stats(self.device_index)
        start=time.monotonic()
        with torch.inference_mode():
            output=self.model.generate(**inputs,do_sample=False,max_new_tokens=768,
                max_time=config.timeout_seconds,use_cache=True,return_dict_in_generate=False,
                **generation_options)
        torch.cuda.synchronize(self.device_index);elapsed=time.monotonic()-start
        tokens=output[:,inputs['input_ids'].shape[1]:]
        raw=self.processor.batch_decode(tokens,skip_special_tokens=True,
            clean_up_tokenization_spaces=False)[0]
        load=0.0 if self._load_reported else self.load_seconds;self._load_reported=True
        return raw,dict(provider_attempted=True,input_tokens=int(inputs['input_ids'].numel()),
            output_tokens=int(tokens.numel()),generation_seconds=elapsed,load_seconds=load,
            peak_vram_bytes=int(torch.cuda.max_memory_allocated(self.device_index)),dtype='bfloat16',device=self.device,
            device_name=torch.cuda.get_device_name(self.device_index),
            format_setup_seconds=format_setup_seconds,timeout_exceeded=elapsed>config.timeout_seconds)
