from collections import Counter
import json
from pathlib import Path
import shutil

import pytest

from musa.generated.controlled_synthetic import (
    BENCHMARK,
    EFFECT_PHRASES,
    EXPECTED_PROFILE_COUNTS,
    ONE_SHOT_FRAMES,
    load_protocol,
    loop_frames,
    matches_query,
    prompt_to_recipe_map,
)

REPO = Path(__file__).resolve().parents[1]


def test_frozen_protocol_checksums_and_structure():
    digest, settings, profiles, recipes, attempts, queries = load_protocol(REPO)
    assert len(digest) == 64
    assert settings["protocol"] == "controlled-synthetic-v1"
    assert settings["renderer"]["sample_rate"] == 48000
    assert settings["renderer"]["channels"] == 1
    assert settings["renderer"]["wav_subtype"] == "FLOAT"
    assert settings["splits"] == {"development": [300], "held-out": [301, 302]}

    assert len(profiles) == 25
    assert dict(Counter((p.instrument_id, p.form) for p in profiles)) == EXPECTED_PROFILE_COUNTS
    assert len(recipes) == 125
    assert len(attempts) == settings["limits"]["attempts"] == 375
    assert len(queries) == 125

    assert all(row.split == "development" and row.seed == 300 for row in attempts[:125])
    assert all(row.split == "held-out" and row.seed in (301, 302) for row in attempts[125:])


def test_prompt_recipe_bijection_and_exact_held_out_matches():
    _, _, profiles, recipes, attempts, queries = load_protocol(REPO)
    prompt_map = prompt_to_recipe_map(recipes)
    assert len(prompt_map) == 125

    held_out = [row for row in attempts if row.split == "held-out"]
    assert len(held_out) == 250

    for query in queries:
        recipe = prompt_map[query.text]
        assert recipe.condition_id == query.condition_id
        assert recipe.prompt == query.text
        positives = [row for row in held_out if matches_query(query, row)]
        assert len(positives) == 2
        assert {row.seed for row in positives} == {301, 302}
        assert all(row.condition_id == query.condition_id for row in positives)

        effect_pool = [row for row in held_out if row.profile_id == query.profile_id]
        assert len(effect_pool) == 10
        assert Counter(row.effect_id for row in effect_pool) == {effect: 2 for effect in EFFECT_PHRASES}
        assert sum(matches_query(query, row) for row in effect_pool) == 2

    # Verify exact frame counts for loops and one-shots and parity across effects.
    by_profile = {p.profile_id: p for p in profiles}
    for row in attempts:
        profile = by_profile[row.profile_id]
        if profile.form == "loop":
            assert row.expected_frames == loop_frames(profile.tempo_bpm)
        else:
            assert row.expected_frames == ONE_SHOT_FRAMES


def _copy_protocol_tree(tmp_path: Path) -> Path:
    for relative in (
        BENCHMARK,
        Path("docs/evaluation/controlled-synthetic-protocol-v1.md"),
        Path("requirements/rm007/synth.lock"),
        Path("requirements/clap.lock"),
        Path("requirements/rm005/models.json"),
        Path("requirements/rm005/mulan.lock"),
        Path("requirements/rm005/clamp3.lock"),
    ):
        src = REPO / relative
        dst = tmp_path / relative
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    return tmp_path


def test_load_protocol_detects_checksum_tampering(tmp_path):
    fake_repo = _copy_protocol_tree(tmp_path)
    queries_path = fake_repo / BENCHMARK / "queries.json"
    rows = json.loads(queries_path.read_text())
    rows[0]["text"] = "Mutated query text"
    queries_path.write_text(json.dumps(rows, indent=2) + "\n")
    with pytest.raises(ValueError, match="frozen RM-007 input changed"):
        load_protocol(fake_repo)


def test_load_protocol_detects_missing_checksum_entry(tmp_path):
    fake_repo = _copy_protocol_tree(tmp_path)
    receipt = fake_repo / BENCHMARK / "SHA256SUMS"
    lines = receipt.read_text().splitlines()
    receipt.write_text("\n".join(lines[:-1]) + "\n")
    with pytest.raises(ValueError, match="incomplete or duplicate RM-007 checksum entries"):
        load_protocol(fake_repo)
