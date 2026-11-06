from pathlib import Path

import pytest

from musa.judging.configuration import build_config,validate_runtime_config
from musa.judging.moss import CODE_HASHES,MODEL_ID,MODEL_REVISION,DECODING,MossRuntime,native_prompt,verify_source
from musa.judging.protocol import sha256_file
from test_judge_runner import setup_input


def test_separate_native_audio_spans_and_disabled_thinking():
    class Tokenizer:
        def apply_chat_template(self,messages,**kwargs):
            assert kwargs['enable_thinking'] is False
            assert kwargs['add_generation_prompt'] is True
            return messages[1]['content']
    p=native_prompt(Tokenizer(),'Judge the candidates.',2)
    assert p.count('<|audio_bos|>')==p.count('<|audio_eos|>')==2
    assert p.index('candidate 1')<p.index('candidate 2')<p.index('Judge the candidates.')
    with pytest.raises(ValueError):native_prompt(Tokenizer(),'query',3)


def test_pinned_native_source_tampering_rejected(tmp_path,monkeypatch):
    import musa.judging.moss as moss
    p=tmp_path/'native.py';p.write_text('reviewed source')
    monkeypatch.setattr(moss,'CODE_HASHES',{'native.py':sha256_file(p)})
    verify_source(tmp_path)
    p.write_text('changed source')
    with pytest.raises(ValueError,match='code hash'):verify_source(tmp_path)


def test_moss_config_keeps_shared_thresholds_and_exact_identity():
    p=Path('benchmarks/judges/v1.4');c=build_config('local_audio',p,device='cuda:0')
    assert (c.model_id,c.model_revision)==(MODEL_ID,MODEL_REVISION)
    assert c.decoding==DECODING
    assert c.environment['custom_code_sha256']==CODE_HASHES
    assert c.environment['gpu_devices']==[0] and c.timeout_seconds==120
    assert c.environment['package_lock_sha256']==sha256_file(Path('requirements/moss.lock'))
    validate_runtime_config(c,p,device='cuda:0')


def test_wrong_identity_fails_before_model_or_code_loading(tmp_path):
    _,ex,c=setup_input(tmp_path)
    r=MossRuntime()
    with pytest.raises(ValueError,match='identity'):r.generate_audio('prompt',[ex.audio_assets[0].path],c)
    assert r.model is None
