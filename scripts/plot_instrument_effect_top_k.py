"""Plot how hit rate, precision, and recall change with k in the saved RM-006 rankings."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from musa.generated.instrument_effect_metrics import METHODS, matches
from scripts.evaluate_instrument_effect import inputs
from scripts.plot_retrieval_depth import plot_depth, top_k

STYLES = {
    "clap": ("CLAP", "#1565a6", "-"),
    "mulan": ("MuQ-MuLan Large", "#b74614", "-"),
    "clamp3": ("CLaMP 3 SAAS", "#087b65", "-"),
    "random": ("Seeded random", "#586170", "--"),
    "metadata": ("Exact prompt labels", "#7750a2", ":"),
}
SCOPES = {
    "full": "Full catalog",
    "within": "After filtering to the requested instrument",
}


def curves(corpus, evidence, *, instrument_only=False):
    receipt, _, queries, _, held_out, _ = inputs(corpus)
    report = json.loads((evidence / "metrics.json").read_bytes())
    if report["receipt"] != receipt:
        raise ValueError("metrics bind a different audited corpus")
    selected = [query for query in queries if (query.effect_id is None) == instrument_only]
    requests = [row.request for row in held_out.values()]
    results = {"full": {}} if instrument_only else {scope: {} for scope in SCOPES}
    for method in METHODS:
        path = evidence / f"{method}.json.gz"
        data = path.read_bytes()
        if sha256(data).hexdigest() != report["rankings_sha256"][method]:
            raise ValueError(f"{method} ranking checksum mismatch")
        rows = json.loads(gzip.decompress(data))["rankings"]
        full, within = [], []
        for query in selected:
            ordered = [requests[index] for index in rows[query.query_id]["order"]]
            full.append([matches(query, request) for request in ordered])
            if not instrument_only:
                within.append([matches(query, request) for request in ordered
                               if request.instrument_id == query.instrument_id])
        results["full"][method] = top_k(full)
        if not instrument_only:
            results["within"][method] = top_k(within)
    return results, len(selected)


def plot(results, query_count, output, *, instrument_only=False):
    title = (
        "Instrument-only retrieval by depth" if instrument_only
        else "How retrieval changes as you look at more results"
    )
    query_kind = "instrument-only" if instrument_only else "instrument-and-effect"
    plot_depth(
        results, output, title=title,
        subtitle=f"Average across {query_count} {query_kind} queries · k shown on a log scale",
        scopes=SCOPES, styles=STYLES, ticks=(1, 5, 10, 32, 64, 160, 320),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path, help="Directory with the audited ledger")
    parser.add_argument("evidence", type=Path, help="Directory with rankings and metrics")
    parser.add_argument("output", type=Path, help="Destination PNG")
    parser.add_argument("--instrument-only", action="store_true",
                        help="Plot the four instrument-only controls on the full catalog.")
    args = parser.parse_args()
    results, query_count = curves(args.corpus, args.evidence, instrument_only=args.instrument_only)
    plot(results, query_count, args.output, instrument_only=args.instrument_only)


if __name__ == "__main__":
    main()
