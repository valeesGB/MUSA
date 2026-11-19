from pathlib import Path

import pytest

from musa.generated.instrument import Clip, candidate_id
from musa.generated.instrument_effect import EffectRequest, load_protocol
from musa.generated.instrument_effect_corpus import EffectAttempt, EffectLedger, audit, read_ledger
from musa.retrieval.contracts.artifacts import FileReference

REPO = Path(__file__).resolve().parents[1]
SHA = "a" * 64


def attempt(effect, seed, split, wav, pcm):
    request = EffectRequest(attempt_id=f"piano:{effect}:{seed}", instrument_id="piano",
                            effect_id=effect, seed=seed, split=split, prompt="fixture")
    clip = Clip(candidate_id=candidate_id(request, wav),
                file=FileReference(path=f"objects/{wav}.wav", sha256=wav),
                pcm_sha256=pcm, frames=10, channels=1, sample_rate=10)
    return EffectAttempt(request=request, state="usable", clip=clip)


def test_frozen_inputs_and_effect_attempt_identity():
    _, settings, plan, queries = load_protocol(REPO)
    assert len(plan) == settings["limits"]["attempts"] == 800
    assert len(queries) == 64
    assert all(row.split == "development" for row in plan[:160])
    assert all(row.split == "held-out" for row in plan[160:])
    dry = attempt("dry", 208, "held-out", SHA, SHA)
    delay = attempt("delay", 208, "held-out", SHA, SHA)
    EffectLedger(protocol_sha256=SHA, configuration_sha256=SHA, attempts=[dry, delay])
    duplicate = EffectAttempt(request=dry.request.model_copy(update={"attempt_id": "duplicate"}))
    with pytest.raises(ValueError, match="duplicate attempt identity"):
        EffectLedger(protocol_sha256=SHA, configuration_sha256=SHA, attempts=[dry, duplicate])


@pytest.mark.parametrize("finding", [
    "pending_attempts", "hash_failures", "zero_held_out_positives",
    "cross_split_duplicates", "conflicting_labels", None,
])
def test_each_corpus_gate_blocks_independently(tmp_path, finding):
    dry = attempt("dry", 208, "held-out", "b" * 64, "b" * 64)
    delay = attempt("delay", 208, "held-out", "c" * 64, "c" * 64)
    if finding == "pending_attempts":
        pending = dry.request.model_copy(update={"attempt_id": "piano:dry:209", "seed": 209})
        rows = [dry, delay, EffectAttempt(request=pending)]
    elif finding == "zero_held_out_positives":
        rows = [dry, EffectAttempt(request=delay.request, state="decode_failed", reason="fixture")]
    elif finding == "cross_split_duplicates":
        rows = [dry, delay, attempt("dry", 200, "development", "d" * 64, "b" * 64)]
    elif finding == "conflicting_labels":
        rows = [dry, attempt("delay", 208, "held-out", "c" * 64, "b" * 64)]
    else:
        # Same-label copies within one split are reported and remain eligible.
        rows = [dry, delay, attempt("dry", 209, "held-out", "b" * 64, "b" * 64)]
    ledger = EffectLedger(protocol_sha256=SHA, configuration_sha256=SHA, attempts=rows)
    path = tmp_path / "ledger.json"
    path.write_text(ledger.model_dump_json())
    restored = read_ledger(path, SHA, [row.request for row in rows])
    failures = [dry.request.attempt_id] if finding == "hash_failures" else []
    result = audit(restored, path, failures)
    assert [name for name, items in result["gate_findings"].items() if items] == ([finding] if finding else [])
    assert result["eligible_for_scoring"] is (finding is None)
    assert result["verified_usable_clips"] == sum(row.clip is not None for row in rows) - len(failures)
    if finding is None:
        assert {group["type"] for group in result["collisions"]} == {"wav", "pcm"}
