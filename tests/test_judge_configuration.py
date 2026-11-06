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


def test_v12_changes_only_hosted_identity_and_thinking():
    from musa.judging.protocol import load_protocol, sha256_file
    old_dir = BUNDLE.parent / 'v1.1'
    new_dir = BUNDLE.parent / 'v1.2'
    old, new = load_protocol(old_dir), load_protocol(new_dir)
    assert new['amendment']['parent_protocol_sha256'] == sha256_file(old_dir / 'protocol.json')
    for key in old.keys() - {'name', 'amendment'}:
        assert new[key] == old[key]
    for name in ('prompt.txt', 'caption_prompt.txt'):
        assert (old_dir / name).read_bytes() == (new_dir / name).read_bytes()
    hosted = build_config('hosted_audio', new_dir)
    assert hosted.model_id == hosted.model_revision == 'gemini-3.5-flash-lite'
    assert hosted.decoding['thinking_level'] == 'minimal'
    validate_runtime_config(hosted, new_dir, device='cuda:0')
    for family in ('local_audio', 'caption_text'):
        before, after = build_config(family, old_dir), build_config(family, new_dir)
        assert before.model_id == after.model_id
        assert before.model_revision == after.model_revision
        assert before.decoding == after.decoding
