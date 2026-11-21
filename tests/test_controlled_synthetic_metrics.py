import json
from pathlib import Path

import pytest

from musa.generated.controlled_synthetic import (
    EFFECT_PHRASES,
    RecipeAttributes,
    SynthQuery,
    SynthRequest,
)
from musa.generated.controlled_synthetic_metrics import (
    MODELS,
    average_precision,
    measure,
    paired_differences,
    ranked,
    reference_scores,
)
from scripts.evaluate_controlled_synthetic import (
    candidate_receipts,
    inputs,
    reference,
    report,
    write_gz,
)
from scripts.plot_controlled_synthetic_top_k import curves

REPO = Path(__file__).resolve().parents[1]
PORTABLE_CORPUS = REPO / "docs/experiments/artifacts/controlled-synthetic-v1-corpus"


def _req(profile_id, effect_id, seed, instrument_id="synth_bass"):
    attrs = RecipeAttributes(
        instrument_id=instrument_id,
        form="one_shot",
        tempo_bpm=None,
        key=None,
        pitch="C2" if profile_id == "bass-shot-01" else "E2",
        groove=None,
        percussion_voice=None,
        effect_id=effect_id,
    )
    return SynthRequest(
        attempt_id=f"{profile_id}:{effect_id}:{seed}",
        condition_id=f"{profile_id}:{effect_id}",
        profile_id=profile_id,
        instrument_id=instrument_id,
        form="one_shot",
        effect_id=effect_id,
        seed=seed,
        split="held-out",
        prompt=f"prompt:{profile_id}:{effect_id}",
        expected_frames=120000,
        attributes=attrs,
    )


def _query(profile_id, effect_id):
    req = _req(profile_id, effect_id, 301)
    return SynthQuery(
        query_id=req.condition_id,
        condition_id=req.condition_id,
        profile_id=profile_id,
        effect_id=effect_id,
        text=req.prompt,
        required_attributes=req.attributes,
    )


def test_hand_ranked_hit_recall_precision_ap_and_effect_only_ap():
    effects = tuple(EFFECT_PHRASES)
    seeds = (301, 302)
    # 2 profiles x 5 effects x 2 seeds = 20 candidates (10 per profile)
    requests = [
        _req(pid, eff, seed)
        for pid in ("bass-shot-01", "bass-shot-02")
        for eff in effects
        for seed in seeds
    ]
    ids = [f"cand-{i:02d}" for i in range(len(requests))]
    q = _query("bass-shot-01", "delay")

    # Place one distractor from bass-shot-02 at rank 1, then target delay:301 at rank 2,
    # then a tie between bass-shot-01:dry:301 and target delay:302 at score 0.5
    # (candidate_id breaks the tie: bass-shot-01:dry:301 is cand-00 < cand-05 delay:302).
    scores = [0.1] * len(requests)
    # Index 10 is bass-shot-02:dry:301 (rank 1, non-matching profile)
    scores[10] = 1.0
    # Index 4 is bass-shot-01:delay:301 (rank 2 full, rank 1 effect-only!)
    scores[4] = 0.8
    # Index 0 is bass-shot-01:dry:301 (tied at 0.5 -> cand-00 wins tie -> rank 3 full, rank 2 effect-only)
    scores[0] = 0.5
    # Index 5 is bass-shot-01:delay:302 (tied at 0.5 -> cand-05 loses tie -> rank 4 full, rank 3 effect-only)
    scores[5] = 0.5

    r = ranked(ids, scores)
    assert r["order"][:4] == [10, 4, 0, 5]

    measured = measure({q.query_id: r}, [q], requests, effects, seeds, expected_effect_pool=10)
    qm = measured["per_query"][q.query_id]

    assert qm["hit_at_1"] == 0.0
    assert qm["hit_at_5"] == 1.0
    assert qm["hit_at_10"] == 1.0
    assert qm["recall_at_1"] == 0.0
    assert qm["recall_at_5"] == 1.0
    assert qm["precision_at_1"] == 0.0
    assert qm["precision_at_5"] == pytest.approx(2 / 5)
    assert qm["precision_at_10"] == pytest.approx(2 / 10)
    assert qm["correct_at_5"] == 2
    # Full ranking positives at ranks 2 and 4 -> AP = (1/2 + 2/4) / 2 = 0.5
    assert qm["full_ap"] == pytest.approx(0.5)
    # Effect-only (filtered to bass-shot-01) positives at ranks 1 and 3 -> AP = (1/1 + 2/3) / 2 = 5/6
    assert qm["effect_only_ap"] == pytest.approx((1.0 + 2.0 / 3.0) / 2.0)

    # Same-seed check for delay vs dry:
    # seed 301: delay (0.8) > dry (0.5) -> win; seed 302: delay (0.5) > dry (0.1) -> win
    pair_dry = measured["same_seed"]["directed_pairs"]["delay"]["dry"]
    assert pair_dry["wins"] == 2 and pair_dry["ties"] == 0 and pair_dry["losses"] == 0
    assert pair_dry["win_credit"] == pytest.approx(1.0)

    # Partial-attribute diagnostics on the one-shot query:
    pa1 = measured["partial_attributes"]["1"]
    assert pa1["instrument"] == {"queries_with_hit": 1, "applicable_queries": 1, "hit_rate": 1.0}
    assert pa1["form"] == {"queries_with_hit": 1, "applicable_queries": 1, "hit_rate": 1.0}
    assert pa1["dry_profile"] == {"queries_with_hit": 0, "applicable_queries": 1, "hit_rate": 0.0}
    assert pa1["effect"] == {"queries_with_hit": 0, "applicable_queries": 1, "hit_rate": 0.0}
    assert pa1["exact"] == {"queries_with_hit": 0, "applicable_queries": 1, "hit_rate": 0.0}
    assert pa1["tempo"] == {"queries_with_hit": 0, "applicable_queries": 0, "hit_rate": None}
    assert pa1["pitch"] == {"queries_with_hit": 0, "applicable_queries": 1, "hit_rate": 0.0}
    pa5 = measured["partial_attributes"]["5"]
    assert pa5["dry_profile"]["hit_rate"] == 1.0
    assert pa5["pitch"]["hit_rate"] == 1.0
    assert pa5["effect"]["hit_rate"] == 1.0
    assert pa5["exact"]["hit_rate"] == 1.0


def test_artifact_only_replay_and_curves_on_published_corpus(tmp_path):
    receipt, settings, queries, development, held_out, coverage = inputs(PORTABLE_CORPUS)
    assert len(development) == 125
    assert len(held_out) == 250
    assert len(queries) == 125

    # Write real random & metadata reference rankings + deterministic mock model rankings
    for method in ("random", "metadata"):
        write_gz(tmp_path / f"{method}.json.gz", reference(method, receipt, settings, queries, held_out))

    held_ids = list(held_out)
    dev_ids = list(development)
    held_reqs = [row.request for row in held_out.values()]
    dev_reqs = [row.request for row in development.values()]

    for offset, model in enumerate(MODELS):
        # Deterministic synthetic scores: metadata + slight offset for paired-diff verification
        seed = 100 + offset
        dev_rank = {
            q.query_id: ranked(dev_ids, reference_scores("random", dev_ids, dev_reqs, q, seed))
            for q in queries
        }
        held_rank = {
            q.query_id: ranked(
                held_ids,
                [
                    (1.0 if (offset == 0 and req.condition_id == q.condition_id) else 0.0)
                    + s * 1e-4
                    for req, s in zip(held_reqs, reference_scores("random", held_ids, held_reqs, q, seed), strict=True)
                ],
            )
            for q in queries
        }
        write_gz(
            tmp_path / f"{model}.json.gz",
            {
                "receipt": receipt,
                "method": model,
                "runtime": {"python": "3.12.12", "device": "fixture"},
                "wall_seconds": 1.0,
                "development_smoke": candidate_receipts(development.values()),
                "development_rankings": dev_rank,
                "catalog": candidate_receipts(held_out.values()),
                "rankings": held_rank,
            },
        )

    first = report(tmp_path, receipt, settings, queries, development, held_out, coverage)
    (tmp_path / "metrics.json").write_text(json.dumps(first, indent=2, sort_keys=True) + "\n")
    replayed = report(tmp_path, receipt, settings, queries, development, held_out, coverage)
    assert first == replayed

    assert first["results"]["metadata"]["overall"]["hit_at_1"] == 1.0
    assert first["results"]["metadata"]["overall"]["recall_at_1"] == 0.5
    assert first["results"]["metadata"]["overall"]["recall_at_5"] == 1.0
    assert first["results"]["metadata"]["overall"]["full_ap"] == 1.0
    assert first["results"]["metadata"]["overall"]["effect_only_ap"] == 1.0
    assert first["results"]["clap"]["overall"]["hit_at_1"] == 1.0
    assert "clap_minus_mulan" in first["paired_differences"]
    assert first["paired_differences"]["clap_minus_mulan"]["overall"]["hit_at_1"] > 0.5

    depth_curves, query_count = curves(PORTABLE_CORPUS, tmp_path)
    assert query_count == 125
    assert len(depth_curves["full"]["metadata"]["k"]) == 250
    assert len(depth_curves["effect_only"]["metadata"]["k"]) == 10
    assert depth_curves["full"]["metadata"]["hit_rate"][0] == pytest.approx(1.0)
    assert depth_curves["full"]["metadata"]["recall"][1] == pytest.approx(1.0)


def test_published_retrieval_replay_without_inference():
    from musa.retrieval.contracts.artifacts import file_hash

    evidence = REPO / "docs/experiments/artifacts/controlled-synthetic-v1-retrieval"
    for line in (evidence / "SHA256SUMS").read_text().splitlines():
        expected_sha, relative = line.split("  ", 1)
        assert file_hash(REPO / relative) == expected_sha

    receipt, settings, queries, development, held_out, coverage = inputs(PORTABLE_CORPUS)
    saved = json.loads((evidence / "metrics.json").read_bytes())
    replayed = report(evidence, receipt, settings, queries, development, held_out, coverage)
    assert saved == replayed
    assert saved["held_out_clips"] == 250
    assert saved["queries"] == 125
    assert (evidence / "top-k.png").is_file()
    assert (evidence / "partial-attributes.png").is_file()

    # Verify frozen ranking .json.gz files are unchanged from TASK-058.
    assert saved["rankings_sha256"] == {
        "clap": "64fe4cfc4c356de4ca8cf23da7cd4acba55e49a86a9e3134098221f2edc6d024",
        "mulan": "3f24fb5f04b928fbe71e58ce451c056fd1c95692444e3875b888bf8431abb168",
        "clamp3": "d58e18f492d62cc1f5e4f5e16912923d7d8985d72cda0a2d7c0f74dd2329a346",
        "random": "eec7e240b16741c80beca00f287dc66786da93e49c0b5eb5567f6c3d8f7c279b",
        "metadata": "52f6efa05d63078f715b2cb3c0cc2961f6cc4afa1d5120f44cd0ab4fdcf3ca7b",
    }

    expected_denoms = {
        "instrument": 125,
        "form": 125,
        "instrument_and_form": 125,
        "tempo": 65,
        "groove": 65,
        "key": 40,
        "pitch": 60,
        "dry_profile": 125,
        "effect": 125,
        "exact": 125,
    }
    for method in ("clap", "mulan", "clamp3", "random", "metadata"):
        res = saved["results"][method]
        for k in ("1", "5", "10"):
            pa = res["partial_attributes"][k]
            assert {attr: pa[attr]["applicable_queries"] for attr in expected_denoms} == expected_denoms
            assert pa["exact"]["queries_with_hit"] == res["cutoffs"][k]["queries_with_hit"]

    depth_curves, query_count = curves(PORTABLE_CORPUS, evidence)
    assert query_count == 125
    assert len(depth_curves["full"]["clap"]["k"]) == 250
    assert len(depth_curves["effect_only"]["clap"]["k"]) == 10
