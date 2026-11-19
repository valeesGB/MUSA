"""Frozen RM-006 instrument/effect requests and queries."""

from collections import Counter
from itertools import product
import json
from pathlib import Path

from musa.generated.instrument import Query, Request, load_protocol as load_instrument_protocol
from musa.generated.stable_audio import CONTROLS, MODEL_ID, MODEL_REVISION, SOURCE_REVISION
from musa.retrieval.clap import settings as clap_settings
from musa.retrieval.contracts.artifacts import file_hash

PROTOCOL = "instrument-effect-v1"
BENCHMARK = Path("benchmarks") / PROTOCOL
PROTOCOL_NOTE = "docs/evaluation/instrument-effect-protocol-v1.md"
PINS = (
    "requirements/generation.lock", "requirements/generation-flash.lock",
    "requirements/generation-snapshot.json", "requirements/clap.lock",
    "requirements/rm005/models.json", "requirements/rm005/mulan.lock",
    "requirements/rm005/clamp3.lock",
)
SPLITS = {"development": list(range(200, 208)), "held-out": list(range(208, 240))}
EFFECTS = {
    "dry": "Use a dry recording with no added effects.",
    "hall_reverb": "Add hall reverb with a long decay.",
    "delay": "Add delay with clearly audible echo repeats.",
    "low_pass": "Apply a low-pass filter that clearly cuts the high frequencies.",
    "overdrive": "Apply audible overdrive distortion.",
}


class EffectRequest(Request):
    effect_id: str


class EffectQuery(Query):
    effect_id: str | None


def inherited_settings(repo):
    _, pilot, _, _ = load_instrument_protocol(repo)
    rechecked = {
        "repository": MODEL_ID, "checkpoint_revision": MODEL_REVISION,
        "implementation_revision": SOURCE_REVISION, "duration_seconds": CONTROLS["duration"],
        "steps": CONTROLS["steps"], "batch_size": CONTROLS["batch_size"],
    }
    clap = clap_settings()
    if pilot["generator"] != rechecked or pilot["retrieval"]["checkpoint_sha256"] != clap["checkpoint"]["sha256"]:
        raise ValueError("upstream adapter pins disagree with the frozen RM-005 pilot")
    alternative = json.loads((repo / "requirements/rm005/models.json").read_bytes())
    return {
        "targets": pilot["targets"], "prompt_template": pilot["prompt_template"],
        "generator": {**rechecked, "controls": CONTROLS, "model_half": True, "wav_subtype": "FLOAT"},
        "models": {"clap": clap, "mulan": alternative["mulan"], "clamp3": alternative["clamp3"]},
    }


def planned_attempts(settings):
    return [
        EffectRequest(
            attempt_id=f"{target['id']}:{effect}:{seed}", instrument_id=target["id"], effect_id=effect,
            split=split, seed=seed, prompt=f"{settings['prompt_template'].format(instrument=target['name'])} {suffix}",
        )
        for split, seeds in SPLITS.items()
        for target in settings["targets"]
        for effect, suffix in EFFECTS.items()
        for seed in seeds
    ]


def load_protocol(repo):
    root = repo / BENCHMARK
    receipt = root / "SHA256SUMS"
    expected = {str(BENCHMARK / f"{name}.json") for name in ("settings", "attempts", "queries")}
    expected.update((PROTOCOL_NOTE, *PINS))
    entries = [line.split("  ", 1) for line in receipt.read_text().splitlines()]
    if len(entries) != len(expected) or {relative for _, relative in entries} != expected:
        raise ValueError("incomplete or duplicate RM-006 checksum entries")
    for digest, relative in entries:
        if file_hash(repo / relative) != digest:
            raise ValueError(f"frozen RM-006 input changed: {relative}")

    settings, attempts, queries = [
        json.loads((root / f"{name}.json").read_bytes()) for name in ("settings", "attempts", "queries")
    ]
    for key, value in inherited_settings(repo).items():
        if settings[key] != value:
            raise ValueError(f"inherited RM-006 settings changed: {key}")
    if settings["splits"] != SPLITS or settings["effects"] != EFFECTS:
        raise ValueError("invalid frozen seed or effect grid")
    plan = [EffectRequest.model_validate(row) for row in attempts]
    if plan != planned_attempts(settings) or len({row.attempt_id for row in plan}) != 800:
        raise ValueError("invalid RM-006 attempt grid or execution order")

    query_rows = [EffectQuery.model_validate(row) for row in queries]
    target_ids = [target["id"] for target in settings["targets"]]
    counts = Counter((query.instrument_id, query.effect_id) for query in query_rows)
    expected_counts = dict.fromkeys(product(target_ids, EFFECTS), 3)
    expected_counts.update(dict.fromkeys(product(target_ids, [None]), 1))
    if (counts != expected_counts or len({q.query_id for q in query_rows}) != 64
            or len({q.text.strip().casefold() for q in query_rows if q.text.strip()}) != 64):
        raise ValueError("invalid RM-006 query coverage or identities")
    return file_hash(receipt), settings, plan, query_rows
