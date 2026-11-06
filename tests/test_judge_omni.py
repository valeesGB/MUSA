import json
from pathlib import Path

import pytest

from musa.judging.configuration import build_config,validate_runtime_config
from musa.judging.contracts import digest
from musa.judging.omni import OmniAdapter,OmniRuntime,MODEL_ID,MODEL_REVISION,OUTPUT_FORMAT,final_channel
from test_judge_runner import setup_input,success


def test_native_final_channel_is_not_json_repair():
    assert final_channel('<think>reasoning</think>\n {"x":1}')=='{"x":1}'
    assert final_channel(' {"x":1} ')=='{"x":1}'
    for raw in ['<think>unfinished','<think>a</think><think>b</think>{"x":1}']:
        with pytest.raises(ValueError):final_channel(raw)
    assert final_channel('```json\n{}\n```').startswith('```')


def test_omni_configuration_is_fresh_and_thresholds_unchanged():
    p=Path('benchmarks/judges/v1.3')
    config=build_config('local_audio',p,device='cuda:0,1')
    assert (config.model_id,config.model_revision)==(MODEL_ID,MODEL_REVISION)
    assert config.decoding['output_format']==OUTPUT_FORMAT
    assert config.decoding['max_new_tokens']==4096 and 'format_enforcer' not in config.decoding
    assert config.timeout_seconds==180 and config.environment['gpu_devices']==[0,1]
    assert config.environment['package_lock_sha256']!=build_config('local_audio',Path('benchmarks/judges/v1.2')).environment['package_lock_sha256']
    validate_runtime_config(config,p,device='cuda:0,1')
    old=json.loads(Path('benchmarks/judges/v1.2/protocol.json').read_text())
    new=json.loads((p/'protocol.json').read_text())
    for key in ['pilot','splits','dimensions','systems','top_k','presentation','final','analysis']:
        assert new[key]==old[key]
    assert digest(config.model_dump(mode='json'))!=digest(build_config('local_audio',Path('benchmarks/judges/v1.2')).model_dump(mode='json'))


def test_native_output_keeps_raw_and_rejects_fences_and_metadata(tmp_path):
    _,execution,config=setup_input(tmp_path,model_id=MODEL_ID,model_revision=MODEL_REVISION)
    expected=success(execution).judgment
    class Runtime:
        raw='<think>Private native reasoning.</think>\n'+expected.model_dump_json()
        def generate_audio(self,*args,**kwargs):return self.raw,{'provider_attempted':True}
    runtime=Runtime();adapter=OmniAdapter(runtime)
    result=adapter.judge(execution,config)
    assert result.judgment==expected and result.raw_response==runtime.raw
    for raw in ['<think>unfinished','<think>x</think>```json\n'+expected.model_dump_json()+'\n```',expected.model_dump_json().replace('"request"','"wrong"')]:
        runtime.raw=raw
        assert adapter.judge(execution,config).judgment.error.code=='malformed_output'


def test_runtime_rejects_identity_or_grammar_before_loading(tmp_path):
    _,ex,config=setup_input(tmp_path)
    runtime=OmniRuntime()
    with pytest.raises(ValueError,match='identity'):
        runtime.generate_audio('prompt',[ex.audio_assets[0].path],config)
    assert runtime.model is None
