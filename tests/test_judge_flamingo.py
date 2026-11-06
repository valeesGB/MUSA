import pytest

from musa.judging.flamingo import CANDIDATES, FlamingoAdapter, build_flamingo_config
from musa.judging.runner import Runner
from test_judge_local import inputs, Runtime


@pytest.mark.parametrize('candidate', CANDIDATES)
def test_flamingo_binding_failures_and_resume(tmp_path, candidate):
    execution, config, raw = inputs(tmp_path)
    import hashlib
    import soundfile as sf
    import numpy as np
    path = tmp_path / "opaque.wav"
    sf.write(path, np.ones(1600) * .1, 16000, subtype="FLOAT")
    execution.audio_assets[0].processed_audio_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    config.model_id, config.model_revision = CANDIDATES[candidate][:2]
    runtime = Runtime(raw)
    adapter = FlamingoAdapter(candidate, runtime)
    runner = Runner(tmp_path / 'runs', sleep=lambda _: None)
    first = runner.run(execution, config, adapter)
    assert first.state == 'complete'
    assert runner.run(execution, config, adapter) == first
    assert len(runtime.calls) == 1
    config.model_revision = 'changed'
    rejected = adapter.judge(execution, config)
    assert rejected.judgment.error.code == 'invalid_configuration'
    assert len(runtime.calls) == 1
    config.model_revision = CANDIDATES[candidate][1]
    for bad in ('not JSON', raw.replace('"candidate_id": "opaque"', '"candidate_id": "other"')):
        result = FlamingoAdapter(candidate, Runtime(bad)).judge(execution, config)
        assert result.judgment.error.code == 'malformed_output'
        assert result.raw_response == bad
    result = FlamingoAdapter(candidate, Runtime(raw, timeout_exceeded=True)).judge(execution, config)
    assert result.judgment.error.code == 'timeout'
    tmp_path.joinpath('opaque.wav').unlink()
    assert adapter.judge(execution, config).judgment.error.code == 'input_error'
    assert len(runtime.calls) == 1


def test_candidate_configuration_versions_identity_and_lock():
    from pathlib import Path
    from musa.judging.protocol import sha256_file
    for candidate, identity in CANDIDATES.items():
        config = build_flamingo_config(candidate, Path('benchmarks/judges/v1.1'))
        assert (config.model_id, config.model_revision) == identity[:2]
        assert config.environment['package_lock_sha256'] == sha256_file(Path('requirements/flamingo.lock'))
        assert config.environment['candidate_version'] == 'flamingo-development-v1'


def test_transformers5_bridge_enforces_tokens_and_eos():
    from lmformatenforcer import RegexParser
    from musa.judging.flamingo_format import tokenizer_data, prefix_function
    from musa.judging.structured import TokenizerSnapshot
    class Tokenizer:
        eos_token_id = 3
        all_special_ids = [3]
        def encode(self, text): return [0]
        def decode(self, ids): return ''.join('0ab!'[i] for i in ids)
    class Sent:
        def __init__(self, ids): self.ids = ids
        def tolist(self): return self.ids
    data = tokenizer_data(TokenizerSnapshot(Tokenizer()), vocab_size=4)
    allowed = prefix_function(data, RegexParser('ab'))
    assert allowed(0, Sent([0])) == [1]
    assert allowed(0, Sent([0, 1])) == [2]
    assert allowed(0, Sent([0, 1, 2])) == [3]
