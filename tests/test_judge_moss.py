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


def test_structured_profile_rejects_missing_or_unconfigured_grammar():
    from types import SimpleNamespace
    from musa.judging.moss import STRUCTURED_DECODING
    r=MossRuntime()
    with pytest.raises(ValueError,match='requires'):
        r._generation_options(SimpleNamespace(decoding=STRUCTURED_DECODING),None)
    with pytest.raises(ValueError,match='unconfigured'):
        r._generation_options(SimpleNamespace(decoding=DECODING),'grammar')
    assert r._generation_options(SimpleNamespace(decoding=DECODING),None)=={}


def test_structured_profile_keeps_original_model_prompt_and_gates():
    import json
    from musa.judging.moss import STRUCTURED_DECODING
    p=Path('benchmarks/judges/v1.5');c=build_config('local_audio',p,device='cuda:0')
    assert c.decoding==STRUCTURED_DECODING
    assert c.environment['package_lock_sha256']==sha256_file(Path('requirements/moss-structured.lock'))
    old=json.loads(Path('benchmarks/judges/v1.4/protocol.json').read_text())
    new=json.loads((p/'protocol.json').read_text())
    for key in ['pilot','splits','dimensions','systems','top_k','presentation','final','analysis']:
        assert new[key]==old[key]
    assert (p/'prompt.txt').read_bytes()==Path('benchmarks/judges/v1.4/prompt.txt').read_bytes()


def test_moss_adapter_constrains_generation_without_repairing_outputs(tmp_path):
    import json,re
    from musa.judging.moss import MossAdapter,STRUCTURED_DECODING
    from test_judge_runner import success
    _,ex,c=setup_input(tmp_path,model_id=MODEL_ID,model_revision=MODEL_REVISION)
    c=c.model_copy(update={'decoding':STRUCTURED_DECODING})
    judgment=success(ex).judgment
    fields=judgment.model_dump(mode='json')
    raw=json.dumps({k:fields[k] for k in ('schema_version','request_id','presentation_id','family','mode','status','candidates','preference','error')},separators=(',',':'))
    class Runtime:
        def generate_audio(self,prompt,paths,config,*,response_regex):
            assert re.fullmatch(response_regex,raw)
            return raw,{'provider_attempted':True}
    a=MossAdapter(Runtime())
    assert a.judge(ex,c).judgment==judgment
    raw=raw.replace('"rated"','"supported"')
    class BadRuntime:
        def generate_audio(self,*args,**kwargs):return raw,{'provider_attempted':True}
    result=MossAdapter(BadRuntime()).judge(ex,c)
    assert result.judgment.error.code=='malformed_output' and result.raw_response==raw
