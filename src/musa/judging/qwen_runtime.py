"""Offline pinned Qwen generation; no endpoints or automatic remote-code loading."""
from __future__ import annotations
import time
from pathlib import Path
from .contracts import RunConfig

AUDIO_MODEL = 'Qwen/Qwen2-Audio-7B-Instruct'
AUDIO_REVISION = '0a095220c30b7b31434169c3086508ef3ea5bf0a'
TEXT_MODEL = 'Qwen/Qwen2.5-7B-Instruct'
TEXT_REVISION = 'a09a35458c702b33eeacc393d103063234e8bc28'


class QwenRuntime:
    def __init__(self, model_id: str, revision: str, device: str = 'cuda:0'):
        if (model_id, revision) not in ((AUDIO_MODEL,AUDIO_REVISION),(TEXT_MODEL,TEXT_REVISION)):
            raise ValueError('runtime accepts only frozen public Qwen identities')
        if not device.startswith('cuda:'):
            raise ValueError('explicit CUDA device required')
        self.model_id,self.revision,self.device=model_id,revision,device
        self.model=None
        self.processor=None
        self.load_seconds=None
        self._load_reported=False
        self._enforcer_tokenizer_data=None

    def _load(self):
        if self.model is not None:
            return
        import torch
        from transformers import AutoModelForCausalLM,AutoProcessor,AutoTokenizer,Qwen2AudioForConditionalGeneration
        start=time.monotonic()
        cls=Qwen2AudioForConditionalGeneration if self.model_id==AUDIO_MODEL else AutoModelForCausalLM
        model=cls.from_pretrained(self.model_id,revision=self.revision,local_files_only=True,trust_remote_code=False,torch_dtype=torch.bfloat16).to(self.device).eval()
        cls=AutoProcessor if self.model_id==AUDIO_MODEL else AutoTokenizer
        processor=cls.from_pretrained(self.model_id,revision=self.revision,local_files_only=True,trust_remote_code=False)
        torch.cuda.synchronize(self.device)
        self.model,self.processor=model,processor
        self.load_seconds=time.monotonic()-start

    def _format_tools(self):
        from lmformatenforcer.integrations.transformers import build_token_enforcer_tokenizer_data, build_transformers_prefix_allowed_tokens_fn
        return build_token_enforcer_tokenizer_data, build_transformers_prefix_allowed_tokens_fn

    def _generate(self, inputs, config, response_regex=None):
        import torch
        if config.model_id!=self.model_id or config.model_revision!=self.revision:
            raise ValueError('runtime/config identity mismatch')
        if config.environment.get('device',self.device)!=self.device:
            raise ValueError('runtime/config device mismatch')
        if config.seed!=20261106 or config.decoding.get('max_new_tokens',768)!=768:
            raise ValueError('runtime requires frozen seed and token limit')
        if config.decoding.get('do_sample',False) is not False:
            raise ValueError('frozen runtime requires greedy decoding')
        generation_kwargs={}
        format_start=time.monotonic()
        if response_regex is not None:
            from .structured import FORMAT, TokenizerSnapshot
            if config.decoding.get('format_enforcer') != FORMAT:
                raise ValueError('unconfigured format enforcement')
            from lmformatenforcer import RegexParser
            build_token_enforcer_tokenizer_data, build_transformers_prefix_allowed_tokens_fn = self._format_tools()
            tokenizer=getattr(self.processor, 'tokenizer', self.processor)
            if self._enforcer_tokenizer_data is None:
                size=self.model.get_output_embeddings().weight.shape[0]
                self._enforcer_tokenizer_data=build_token_enforcer_tokenizer_data(TokenizerSnapshot(tokenizer),vocab_size=min(len(tokenizer),size))
            generation_kwargs['prefix_allowed_tokens_fn']=build_transformers_prefix_allowed_tokens_fn(self._enforcer_tokenizer_data,RegexParser(response_regex))
        elif config.decoding.get('format_enforcer'):
            raise ValueError('configured judgment requires a response grammar')
        torch.manual_seed(config.seed if config.seed is not None else 20261106)
        torch.cuda.manual_seed_all(config.seed if config.seed is not None else 20261106)
        inputs=inputs.to(self.device)
        torch.cuda.synchronize(self.device)
        torch.cuda.reset_peak_memory_stats(self.device)
        start=time.monotonic()
        with torch.inference_mode():
            output=self.model.generate(**inputs,do_sample=False,max_new_tokens=int(config.decoding.get('max_new_tokens',768)),max_time=config.timeout_seconds,**generation_kwargs)
        torch.cuda.synchronize(self.device)
        elapsed=time.monotonic()-start
        tokens=output[:,inputs['input_ids'].shape[1]:]
        decoder=getattr(self.processor, 'tokenizer', self.processor)
        raw=decoder.batch_decode(tokens,skip_special_tokens=True,clean_up_tokenization_spaces=False)[0]
        load_seconds=0.0 if self._load_reported else self.load_seconds
        self._load_reported=True
        return raw,{'provider_attempted':True,'format_setup_seconds':start-format_start,'input_tokens':int(inputs['input_ids'].numel()),'output_tokens':int(tokens.numel()),'generation_seconds':elapsed,'load_seconds':load_seconds,'peak_vram_bytes':int(torch.cuda.max_memory_allocated(self.device)),'device':self.device,'dtype':'bfloat16','timeout_exceeded':elapsed>config.timeout_seconds}

    def generate_audio(self,prompt: str,audio_paths: list[str],config: RunConfig,*,response_regex=None):
        if self.model_id!=AUDIO_MODEL:
            raise ValueError('audio generation requires audio model')
        self._load()
        import numpy as np
        import soundfile as sf
        audios=[]
        content=[]
        for index,path in enumerate(audio_paths):
            audio,rate=sf.read(Path(path),dtype='float32',always_2d=True)
            if rate!=16000 or audio.shape[1]!=1 or not 0<len(audio)<=480000 or not np.isfinite(audio).all():
                raise ValueError('expected verified mono 16 kHz <=30-second waveform')
            audios.append(audio[:,0])
            content.extend([{'type':'text','text':f'Audio candidate {index+1} in request order:'},{'type':'audio','audio_url':f'opaque-audio-{index}'}])
        content.append({'type':'text','text':prompt})
        text=self.processor.apply_chat_template([{'role':'user','content':content}],add_generation_prompt=True,tokenize=False)
        inputs=self.processor(text=text,audios=audios,sampling_rate=16000,return_tensors='pt',padding=True)
        return self._generate(inputs,config,response_regex)

    def generate_text(self,prompt: str,config: RunConfig,*,response_regex=None):
        if self.model_id!=TEXT_MODEL:
            raise ValueError('text generation requires text model')
        self._load()
        text=self.processor.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True)
        inputs=self.processor([text],return_tensors='pt')
        return self._generate(inputs,config,response_regex)
