from pathlib import Path

import pytest
from pydantic import ValidationError

from musa.generated.instrument import AudioInput, Attempt, Clip, Ledger, candidate_id, load_protocol
from musa.retrieval.contracts.artifacts import FileReference

REPO = Path(__file__).resolve().parents[1]
SHA = "a" * 64


def test_frozen_instrument_ledger_round_trip():
    digest, _, plan, queries = load_protocol(REPO)
    assert len(plan) == 96
    assert len(queries) == 12
    rows = [Attempt(request=request) for request in plan]
    for index, state in enumerate(("running", "generation_failed", "decode_failed",
                                   "interrupted_uncertain", "resource_exhausted")):
        rows[index] = Attempt(request=plan[index], state=state,
                              reason=None if state == "running" else "test")
    for index in (5, 32):
        request = plan[index]
        clip = Clip(candidate_id=candidate_id(request, SHA),
                    file=FileReference(path="objects/audio.wav", sha256=SHA),
                    pcm_sha256=SHA, frames=10, channels=1, sample_rate=10)
        rows[index] = Attempt(request=request, state="usable", clip=clip)
    ledger = Ledger(protocol_sha256=digest, configuration_sha256=SHA, attempts=rows)
    restored = Ledger.model_validate_json(ledger.model_dump_json())
    assert restored == ledger
    restored.check_plan(digest, plan)
    assert restored.check_splits() == [SHA]
    with pytest.raises(ValueError, match="frozen protocol"):
        restored.check_plan(digest, plan[::-1])
    with pytest.raises(ValidationError, match="duplicate"):
        Ledger(protocol_sha256=digest, configuration_sha256=SHA, attempts=[rows[0]] * 2)
    with pytest.raises(ValidationError, match="invalid candidate identity"):
        Attempt(request=plan[0], state="usable", clip=rows[5].clip)
    with pytest.raises(ValidationError, match="extra"):
        AudioInput(candidate_id=SHA, audio_sha256=SHA, instrument_id="piano")


def test_retrieval_replay_preserves_unjudged_slots_and_checks_hashes():
    from musa.generated.instrument import Query, Ranking
    from scripts.evaluate_instrument_pilot import METHODS, baseline, metrics

    other = "b" * 64
    request = load_protocol(REPO)[2][0]
    clip = Clip(candidate_id=candidate_id(request, SHA),
                file=FileReference(path="objects/audio.wav", sha256=SHA),
                pcm_sha256=SHA, frames=10, channels=1, sample_rate=10)
    truth = {clip.candidate_id: "piano"}
    clips = {clip.candidate_id: clip}
    query = Query(query_id="piano-1", instrument_id="piano", text="piano")
    audio = AudioInput(candidate_id=clip.candidate_id, audio_sha256=SHA)
    rows = [
        Ranking(query_id=query.query_id, method=method, candidates=[audio], scores=[1.0])
        for method in METHODS
    ]
    options = {"k": 5, "random_seed": 42}
    assert baseline("random", query, clips, truth, 42) == [clip.candidate_id]
    report = metrics(rows, options, [query], clips, truth)
    assert report["queries"][0]["precision"] == 0.2
    assert report["queries"][0]["recall"] == 1
    assert report["queries"][0]["judged_coverage"] == 0
    assert report["queries"][0]["precision_bounds"] == [0, 0.2]
    with pytest.raises(ValueError, match="ranking coverage"):
        metrics(rows[:-1], options, [query], clips, truth)
    bad = AudioInput(candidate_id=clip.candidate_id, audio_sha256=other)
    rows[0] = Ranking(query_id=query.query_id, method="clap", candidates=[bad], scores=[1.0])
    with pytest.raises(ValueError, match="hash join"):
        metrics(rows, options, [query], clips, truth)
