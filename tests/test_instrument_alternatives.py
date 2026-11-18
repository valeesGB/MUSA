from types import SimpleNamespace

import numpy as np
import pytest
from pydantic import ValidationError

from scripts.evaluate_instrument_alternatives import (
    AlternativeRanking, make_rankings, measure, validate_rankings,
)

FIRST, SECOND = "1" * 64, "2" * 64
HASH = "a" * 64


@pytest.fixture
def evidence():
    clips = {cid: SimpleNamespace(file=SimpleNamespace(sha256=HASH))
             for cid in (SECOND, FIRST)}
    queries = [SimpleNamespace(query_id="piano-1", instrument_id="piano"),
               SimpleNamespace(query_id="piano-2", instrument_id="piano")]
    rows = make_rankings("panns", clips, queries, np.zeros((2, 2)))
    return clips, queries, rows


def test_ties_and_average_precision(evidence):
    clips, queries, rows = evidence
    assert [item.candidate_id for item in rows[0].candidates] == [FIRST, SECOND]
    validate_rankings(rows, "panns", queries, clips)
    result = measure(rows, queries, {FIRST: "bass", SECOND: "piano"}, 1)
    assert result["macro"]["average_precision"] == 0.5
    assert result["macro"]["precision"] == 0


def test_replay_rejects_missing_and_duplicate_rows(evidence):
    clips, queries, rows = evidence
    for invalid in (rows[:1], [rows[0], rows[0]]):
        with pytest.raises(ValueError, match="coverage"):
            validate_rankings(invalid, "panns", queries, clips)


@pytest.mark.parametrize("mutation", ["missing", "hash", "ties", "tag"])
def test_replay_rejects_invalid_rankings(evidence, mutation):
    clips, queries, rows = evidence
    data = rows[0].model_dump()
    expected = "candidate/hash"
    if mutation == "missing":
        data["candidates"].pop()
        data["scores"].pop()
    elif mutation == "hash":
        data["candidates"][0]["audio_sha256"] = "b" * 64
    elif mutation == "ties":
        data["candidates"].reverse()
        expected = "score order"
    else:
        data["scores"][0] = 1.0
        expected = "same tag"
    with pytest.raises(ValueError, match=expected):
        validate_rankings([AlternativeRanking(**data), rows[1]], "panns", queries, clips)


@pytest.mark.parametrize("score", [float("nan"), float("inf"), float("-inf")])
def test_nonfinite_scores_are_rejected(evidence, score):
    clips, queries, rows = evidence
    data = rows[0].model_dump()
    data["scores"][0] = score
    with pytest.raises(ValidationError, match="finite"):
        AlternativeRanking(**data)
    with pytest.raises(ValueError, match="invalid score matrix"):
        make_rankings("panns", clips, queries, np.full((2, 2), score))


def test_duplicate_candidates_are_rejected(evidence):
    _, _, rows = evidence
    data = rows[0].model_dump()
    data["candidates"][1] = data["candidates"][0]
    with pytest.raises(ValidationError, match="duplicate candidates"):
        AlternativeRanking(**data)
