"""Materialize or verify the frozen RM-007 inputs without loading model runtimes."""

import argparse
from collections import Counter
import json
from pathlib import Path

from musa.generated.controlled_synthetic import (
    BENCHMARK,
    PINS,
    PROTOCOL_NOTE,
    build_settings,
    default_profiles,
    load_protocol,
    matches_query,
    planned_attempts,
    planned_queries,
    planned_recipes,
)
from musa.retrieval.contracts.artifacts import file_hash


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def write_protocol(repo: Path) -> None:
    root = repo / BENCHMARK
    settings = build_settings(repo)
    profiles = default_profiles()
    recipes = planned_recipes(profiles)
    attempts = planned_attempts(recipes)
    queries = planned_queries(recipes)

    _write_json(root / "settings.json", settings)
    _write_json(root / "profiles.json", [row.model_dump() for row in profiles])
    _write_json(root / "recipes.json", [row.model_dump() for row in recipes])
    _write_json(root / "attempts.json", [row.model_dump() for row in attempts])
    _write_json(root / "queries.json", [row.model_dump() for row in queries])

    tracked = [
        str(BENCHMARK / "settings.json"),
        str(BENCHMARK / "profiles.json"),
        str(BENCHMARK / "recipes.json"),
        str(BENCHMARK / "attempts.json"),
        str(BENCHMARK / "queries.json"),
        PROTOCOL_NOTE,
        *PINS,
    ]
    lines = [f"{file_hash(repo / relative)}  {relative}" for relative in tracked]
    (root / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Verify (or freeze) the RM-007 protocol.")
    parser.add_argument("--write", action="store_true", help="Write frozen JSON manifests and SHA256SUMS before verifying.")
    args = parser.parse_args(argv)

    repo = Path(__file__).resolve().parents[1]
    if args.write:
        write_protocol(repo)

    digest, _, profiles, recipes, attempts, queries = load_protocol(repo)
    held_out = [row for row in attempts if row.split == "held-out"]
    match_counts = sorted({sum(matches_query(q, a) for a in held_out) for q in queries})
    effect_pools = sorted({sum(a.profile_id == q.profile_id for a in held_out) for q in queries})
    print(json.dumps({
        "receipt_sha256": digest,
        "profiles": len(profiles),
        "conditions": len(recipes),
        "attempts_by_split": dict(Counter(row.split for row in attempts)),
        "queries": len(queries),
        "held_out_matches_per_query": match_counts,
        "effect_only_pool_sizes": effect_pools,
    }, indent=2))


if __name__ == "__main__":
    main()
