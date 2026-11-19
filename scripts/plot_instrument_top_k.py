"""Plot retrieval depth from the expanded RM-005 single-instrument rankings."""

import argparse
import json
from pathlib import Path

from musa.generated.instrument import EXPANDED
from scripts.evaluate_instrument_alternatives import read_rankings
from scripts.evaluate_instrument_pilot import inputs
from scripts.plot_retrieval_depth import plot_depth, top_k

STYLES = {
    "clap": ("CLAP", "#1565a6", "-"),
    "mulan": ("MuQ-MuLan Large", "#b74614", "-"),
    "clamp3": ("CLaMP 3 SAAS", "#087b65", "-"),
    "panns": ("PANNs Cnn14 (fixed tags)", "#a16c00", "-."),
    "random": ("Seeded random", "#586170", "--"),
    "metadata": ("Exact prompt labels", "#7750a2", ":"),
}


def curves(evidence):
    receipt, options, queries, clips, truth = inputs(evidence, verify_files=False, protocol=EXPANDED)
    rankings, hashes, pins = read_rankings(evidence, receipt, options, queries, clips, truth, evidence)
    report = json.loads((evidence / "metrics.json").read_bytes())
    if (hashes != report["rankings_sha256"] or pins != report["model_pins_sha256"]
            or rankings.keys() != STYLES.keys() or report["receipt"] != receipt):
        raise ValueError("rankings disagree with the published RM-005 comparison")

    targets = {query.query_id: query.instrument_id for query in queries}
    results = {
        method: top_k([
            [truth[item.candidate_id] == targets[row.query_id] for item in row.candidates]
            for row in rows
        ])
        for method, rows in rankings.items()
    }
    return results, len(queries)


def plot(results, query_count, output):
    plot_depth(
        {"full": results}, output, title="RM-005 instrument retrieval by depth",
        subtitle=f"Average across {query_count} single-instrument queries · k shown on a log scale",
        scopes={"full": "Full expanded catalog"}, styles=STYLES, ticks=(1, 5, 10, 16, 32, 64),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="Expanded RM-005 evidence directory")
    parser.add_argument("output", type=Path, help="Destination PNG")
    args = parser.parse_args()
    results, query_count = curves(args.evidence)
    plot(results, query_count, args.output)


if __name__ == "__main__":
    main()
