"""Verify the frozen RM-006 inputs without loading model runtimes."""

from collections import Counter
import json
from pathlib import Path

from musa.generated.instrument_effect import load_protocol


def main():
    repo = Path(__file__).resolve().parents[1]
    digest, _, attempts, queries = load_protocol(repo)
    print(json.dumps({
        "receipt_sha256": digest,
        "attempts_by_split": dict(Counter(row.split for row in attempts)),
        "target_queries": sum(row.effect_id is not None for row in queries),
        "control_queries": sum(row.effect_id is None for row in queries),
    }, indent=2))


if __name__ == "__main__":
    main()
