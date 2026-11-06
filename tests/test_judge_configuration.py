from pathlib import Path

import pytest

from musa.judging.configuration import build_config, validate_runtime_config

BUNDLE = Path(__file__).resolve().parents[1] / 'benchmarks/judges/v1'


def test_caption_runtime_rejects_stale_source_and_model_configuration():
    config = build_config('local_audio', BUNDLE, device='cuda:1', caption_generation=True)
    validate_runtime_config(config, BUNDLE, device='cuda:1', caption_generation=True)
    changed = config.model_copy(deep=True)
    changed.environment['implementation_sha256'] = '0' * 64
    with pytest.raises(ValueError, match='environment changed'):
        validate_runtime_config(changed, BUNDLE, device='cuda:1', caption_generation=True)
    with pytest.raises(ValueError, match='environment changed'):
        validate_runtime_config(config, BUNDLE, device='cuda:0', caption_generation=True)
    changed = config.model_copy(update={'model_revision':'different'})
    with pytest.raises(ValueError, match='model_revision'):
        validate_runtime_config(changed, BUNDLE, device='cuda:1', caption_generation=True)


def test_additional_hosted_access_evidence_does_not_relax_runtime_identity():
    config = build_config('hosted_audio', BUNDLE)
    config.environment['zero_charge_evidence_sha256'] = '0' * 64
    validate_runtime_config(config, BUNDLE, device='cuda:0')
    config.decoding['max_new_tokens'] = 999
    with pytest.raises(ValueError, match='decoding'):
        validate_runtime_config(config, BUNDLE, device='cuda:0')
