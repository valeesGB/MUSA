#!/usr/bin/env python3
"""Add MUSA role-score sums to a native classifier ledger without changing it.

Example: uv run --no-sync python scripts/aggregate_classifier_roles.py \
  --input benchmarks/classifier-feasibility-v3/essentia-heldout.json \
  --output data/processed/classifier-roles-v1.json
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from musa.screening import aggregate_role_scores, load_role_mapping, role_mapping_hash


def export_roles(source: Path, output: Path, mapping_path: Path | None = None):
    source = source.resolve()
    output = output.resolve()
    config = load_role_mapping(mapping_path)
    if output == source or output.exists():
        raise FileExistsError("output must be a new file; never overwrite native predictions")
    content = source.read_bytes()
    native = json.loads(content)
    vocabulary = native["vocabulary"]
    records = []
    seen = set()
    for record in native["predictions"]:
        if record["id"] in seen:
            raise ValueError("duplicate native prediction ID")
        seen.add(record["id"])
        roles = aggregate_role_scores(vocabulary, record["scores"],
                                     mapping=config, error=record["error"])
        records.append({**record, "musa_role_aggregation": roles})
    artifact = dict(schema_version="musa-role-score-sums-1", created_at=datetime.now(timezone.utc).isoformat(),
        source_ledger=dict(path=str(source), sha256=hashlib.sha256(content).hexdigest()),
        mapping=config, mapping_sha256=role_mapping_hash(config),
        native_metadata={key: value for key, value in native.items() if key != "predictions"},
        predictions=records)
    encoded = json.dumps(artifact, separators=(",", ":"), allow_nan=False) + "\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents a concurrent writer or symlink from replacing evidence.
    with output.open("x") as stream:
        stream.write(encoded)
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Native vocabulary/predictions JSON ledger")
    parser.add_argument("--output", type=Path, required=True, help="New output JSON; existing files are refused")
    parser.add_argument("--mapping", type=Path, help="Custom versioned mapping JSON")
    args = parser.parse_args()
    try:
        artifact = export_roles(args.input, args.output, args.mapping)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Role aggregation failed: {exc}\n")
    print(f"Exported {len(artifact['predictions'])} predictions with {artifact['mapping']['version']}")


if __name__ == "__main__":
    main()
