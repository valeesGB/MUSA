import copy
import shutil
from pathlib import Path

import pytest

from musa.judging.protocol import load_protocol, selection_digest, validate_protocol

BUNDLE = Path(__file__).resolve().parents[1] / 'benchmarks/judges/v1'


def test_frozen_protocol_and_fixed_denominators():
    p = load_protocol(BUNDLE)
    assert sum(map(len, p['splits'].values())) == 25
    assert p['pilot']['controls']['leakage']['trials'] == 20
    assert p['pilot']['go_thresholds']['rated_semantic_fraction_at_least'] == .9
    assert p['pilot']['go_thresholds']['permanent_error_fraction_at_most'] == .05


def test_modified_prompt_rejected(tmp_path):
    shutil.copytree(BUNDLE, tmp_path / 'bundle')
    (tmp_path / 'bundle/prompt.txt').write_text('changed')
    with pytest.raises(ValueError, match='hash mismatch'):
        load_protocol(tmp_path / 'bundle')


@pytest.mark.parametrize('change', ['overlap', 'denominator', 'caption', 'paid'])
def test_contract_mutations_rejected(change):
    p = copy.deepcopy(load_protocol(BUNDLE))
    if change == 'overlap':
        p['splits']['pilot'][0] = p['splits']['development'][0]
    elif change == 'denominator':
        del p['pilot']['metric_denominators']['identity_tie_fraction_at_least']
    elif change == 'caption':
        p['dimensions']['musical_fit']['caption_text'] = True
    else:
        p['authorization']['paid_hosted_calls'] = True
    with pytest.raises(ValueError):
        validate_protocol(p)


def test_selection_identity_is_stable_and_domain_separated():
    key = selection_digest(20261106, 'pilot', 'repeat', 'listen-02', 'abc')
    assert key == selection_digest(20261106, 'pilot', 'repeat', 'listen-02', 'abc')
    assert key != selection_digest(20261106, 'final', 'repeat', 'listen-02', 'abc')
    with pytest.raises(ValueError):
        selection_digest(1, 'pilot', 'repeat', 'ambiguous|identity')
