from pathlib import Path

import numpy as np
import pytest

from musa.generated.controlled_synthetic import (
    CHANNELS,
    EFFECT_PHRASES,
    SAMPLE_RATE,
    RecipeAttributes,
    SynthRequest,
    load_protocol,
)
from musa.generated.controlled_synthetic_corpus import SynthAttempt, SynthLedger, audit, read_ledger
from musa.generated.controlled_synthetic_dsp import encode_wav_float, render_stem_variants
from musa.generated.instrument import Clip, candidate_id
from musa.retrieval.contracts.artifacts import FileReference
from scripts.generate_instrument_pilot import pcm_digest
from scripts.render_controlled_synthetic_corpus import verify_effect_fixtures

REPO = Path(__file__).resolve().parents[1]
SHA = "a" * 64


def test_dev_rerender_determinism_and_effect_fixtures():
    _, settings, profiles, _, _, _ = load_protocol(REPO)
    summary = verify_effect_fixtures(profiles, settings)
    assert set(summary) == {"perc-shot-02", "bass-shot-01", "pluck-shot-01", "perc-loop-02"}

    # Check bit-identical WAV and PCM hashes across repeated renders for every instrument/form.
    for pid in ("perc-loop-01", "perc-shot-01", "bass-loop-01", "bass-shot-01", "pluck-loop-01", "pluck-shot-01"):
        profile = next(p for p in profiles if p.profile_id == pid)
        first = render_stem_variants(profile, 300, settings)
        second = render_stem_variants(profile, 300, settings)
        for effect in EFFECT_PHRASES:
            assert np.array_equal(first[effect], second[effect])
            assert encode_wav_float(first[effect]) == encode_wav_float(second[effect])
            assert pcm_digest(first[effect], SAMPLE_RATE) == pcm_digest(second[effect], SAMPLE_RATE)
            assert first[effect].shape == (profile.expected_frames, CHANNELS)

        # Held-out seed 301 must differ from dev seed 300 (no cross-split duplicate).
        held_out = render_stem_variants(profile, 301, settings)
        assert pcm_digest(first["dry"], SAMPLE_RATE) != pcm_digest(held_out["dry"], SAMPLE_RATE)


def _fixture_attempt(effect, seed, split, wav, pcm, frames=120000, state="usable", reason=None):
    attrs = RecipeAttributes(
        instrument_id="synth_bass",
        form="one_shot",
        tempo_bpm=None,
        key=None,
        pitch="C2",
        groove=None,
        percussion_voice=None,
        effect_id=effect,
    )
    req = SynthRequest(
        attempt_id=f"bass-shot-01:{effect}:{seed}",
        condition_id=f"bass-shot-01:{effect}",
        profile_id="bass-shot-01",
        instrument_id="synth_bass",
        form="one_shot",
        effect_id=effect,
        seed=seed,
        split=split,
        prompt="fixture",
        expected_frames=120000,
        attributes=attrs,
    )
    clip = None
    if state == "usable":
        clip = Clip(
            candidate_id=candidate_id(req, wav),
            file=FileReference(path=f"objects/{wav}.wav", sha256=wav),
            pcm_sha256=pcm,
            frames=frames,
            channels=CHANNELS,
            sample_rate=SAMPLE_RATE,
        )
    return SynthAttempt(request=req, state=state, clip=clip, reason=reason)


@pytest.mark.parametrize("finding", [
    "pending_attempts",
    "failed_attempts",
    "hash_failures",
    "frame_count_mismatches",
    "incomplete_held_out_conditions",
    "cross_split_duplicates",
    "conflicting_labels",
    None,
])
def test_each_corpus_gate_blocks_independently(tmp_path, finding):
    dry_301 = _fixture_attempt("dry", 301, "held-out", "1" * 64, "1" * 64)
    dry_302 = _fixture_attempt("dry", 302, "held-out", "2" * 64, "2" * 64)
    del_301 = _fixture_attempt("delay", 301, "held-out", "3" * 64, "3" * 64)
    del_302 = _fixture_attempt("delay", 302, "held-out", "4" * 64, "4" * 64)
    rows = [dry_301, dry_302, del_301, del_302]

    if finding == "pending_attempts":
        rows.append(_fixture_attempt("dry", 300, "development", "5" * 64, "5" * 64, state="scheduled"))
    elif finding == "failed_attempts":
        rows.append(_fixture_attempt("dry", 300, "development", "5" * 64, "5" * 64, state="decode_failed", reason="err"))
    elif finding == "frame_count_mismatches":
        rows[3] = _fixture_attempt("delay", 302, "held-out", "4" * 64, "4" * 64, frames=119999)
    elif finding == "incomplete_held_out_conditions":
        rows = [dry_301, dry_302, del_301]
    elif finding == "cross_split_duplicates":
        rows.append(_fixture_attempt("dry", 300, "development", "6" * 64, "1" * 64))
    elif finding == "conflicting_labels":
        rows[2] = _fixture_attempt("delay", 301, "held-out", "3" * 64, "1" * 64)

    ledger = SynthLedger(protocol_sha256=SHA, configuration_sha256=SHA, attempts=rows)
    path = tmp_path / "ledger.json"
    path.write_text(ledger.model_dump_json())
    restored = read_ledger(path, SHA, [row.request for row in rows])
    failures = [dry_301.request.attempt_id] if finding == "hash_failures" else []
    result = audit(restored, path, failures)
    active_findings = [name for name, items in result["gate_findings"].items() if items]
    assert active_findings == ([finding] if finding else [])
    assert result["eligible_for_scoring"] is (finding is None)


def test_published_portable_corpus_receipt():
    import json
    from musa.retrieval.contracts.artifacts import file_hash

    digest, _, _, _, plan, _ = load_protocol(REPO)
    artifact_dir = REPO / "docs/experiments/artifacts/controlled-synthetic-v1-corpus"
    receipt = artifact_dir / "SHA256SUMS"
    for line in receipt.read_text().splitlines():
        expected_sha, relative = line.split("  ", 1)
        assert file_hash(REPO / relative) == expected_sha
    ledger_path = artifact_dir / "ledger.json"
    ledger = read_ledger(ledger_path, digest, plan)
    saved_audit = json.loads((artifact_dir / "audit.json").read_bytes())
    recomputed = audit(
        ledger,
        ledger_path,
        saved_audit["gate_findings"]["hash_failures"],
        dev_rerender_verified=saved_audit["dev_rerender_verified"],
        effect_fixtures_verified=saved_audit["effect_fixtures_verified"],
    )
    assert saved_audit == recomputed
    assert saved_audit["eligible_for_scoring"] is True
    assert saved_audit["attempts"] == 375
    assert saved_audit["verified_usable_clips"] == 375
    assert saved_audit["collisions"] == []

