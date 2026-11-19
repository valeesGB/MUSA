from collections import Counter
from types import SimpleNamespace

import pytest

from musa.generated.instrument_effect import EffectQuery
from musa.generated.instrument_effect_metrics import (
    credit_summary, measure, ranked, reference_scores, same_seed,
)


def request(instrument, effect, seed):
    return SimpleNamespace(instrument_id=instrument, effect_id=effect, seed=seed)


def query(effect):
    return EffectQuery(query_id=effect or "control", instrument_id="piano", effect_id=effect, text="fixture")


def test_hand_ranked_joint_and_within_instrument_ap():
    requests = [
        request("guitar", "dry", 208),
        request("piano", "dry", 208),
        request("piano", "delay", 208),
        request("piano", "dry", 209),
        request("piano", "delay", 209),
        request("guitar", "dry", 209),
    ]
    ids = ["a", "b", "c", "d", "e", "f"]
    scores = [1.0, 0.9, 0.8, 0.8, 0.4, 0.3]
    ordering = ranked(ids, scores)
    assert ordering["order"] == list(range(6))
    rows = measure({"dry": ordering, "control": ordering}, [query("dry"), query(None)],
                   requests, ("dry", "delay"), (208, 209), 5)
    joint = rows["by_query"]["dry"]
    assert joint["within_instrument_ap"] == pytest.approx((1 + 2 / 3) / 2)
    assert joint["full_ap"] == 0.5
    assert joint["precision_at_5"] == 0.4
    assert rows["controls_by_instrument"]["piano"]["full_ap"] == pytest.approx(
        (1 / 2 + 2 / 3 + 3 / 4 + 4 / 5) / 4
    )
    assert rows["control_macro"]["precision_at_5"] == 0.8
    assert rows["within_instrument_top_5_effects"]["dry"] == {"dry": 2, "delay": 2}


def test_same_seed_ties_missing_and_complete_groups():
    effects = ("dry", "delay", "hall_reverb", "overdrive", "low_pass")
    seeds = (208, 209, 210)
    rows = [
        (request("piano", effect, seed), score)
        for seed, scores in zip(seeds, ((2, 2, 1, 0, 1), (1, 2, None, 0, 0), (None, 0, 0, 0, 0)), strict=True)
        for effect, score in zip(effects, scores, strict=True)
        if score is not None
    ]
    requests, scores = zip(*rows, strict=True)
    pairs, groups = same_seed(query("dry"), requests, scores, effects, seeds)
    assert credit_summary(pairs["delay"]) == {
        "wins": 0, "ties": 1, "losses": 1, "complete": 2, "missing": 1, "win_credit": 0.25,
    }
    assert credit_summary(pairs["hall_reverb"]) == {
        "wins": 1, "ties": 0, "losses": 0, "complete": 1, "missing": 2, "win_credit": 1,
    }
    assert credit_summary(groups) == {
        "wins": 0, "ties": 1, "losses": 0, "complete": 1, "missing": 2, "win_credit": 0.5,
    }
    assert credit_summary(Counter())["win_credit"] is None


def test_reference_scores_and_ascending_candidate_id_ties():
    ids = ["b", "a", "c"]
    requests = [request("piano", "dry", 208), request("piano", "dry", 209),
                request("piano", "delay", 208)]
    scores = reference_scores("metadata", ids, requests, query("dry"), 42)
    assert scores == [1, 1, 0]
    assert ranked(ids, scores)["order"] == [1, 0, 2]
    assert reference_scores("metadata", ids, requests, query(None), 42) == [1, 1, 1]
    assert reference_scores("random", ids, requests, query("dry"), 42) == [0, -2, -1]
    with pytest.raises(ValueError, match="invalid score"):
        ranked(ids, [0, 0, float("inf")])
