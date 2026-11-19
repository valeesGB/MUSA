"""Plot how hit rate, precision, and recall change with k in the saved RM-006 rankings."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from musa.generated.instrument_effect_metrics import METHODS, matches
from scripts.evaluate_instrument_effect import inputs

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


def top_k(relevance):
    """Macro-average only depths available to every query in the scope."""
    k = np.arange(1, min(map(len, relevance)) + 1)
    hits = np.cumsum([row[:len(k)] for row in relevance], axis=1)
    total = np.asarray([sum(row) for row in relevance])[:, None]
    if np.any(total == 0):
        raise ValueError("every query must have a relevant clip")
    return {
        "k": k,
        "hit_rate": (hits > 0).mean(axis=0),
        "precision": (hits / k).mean(axis=0),
        "recall": (hits / total).mean(axis=0),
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
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator, PercentFormatter

    metrics = (("hit_rate", "Hit@k"), ("precision", "Precision@k"), ("recall", "Recall@k"))
    width = 8 if instrument_only else 11
    fig, axes = plt.subplots(len(metrics), len(results), figsize=(width, 9.7),
                             sharex="col", sharey=True, squeeze=False)
    fig.subplots_adjust(left=0.10, right=0.97, bottom=0.14, top=0.86, wspace=0.15, hspace=0.18)
    title = "Instrument-only retrieval by depth" if instrument_only else "How retrieval changes as you look at more results"
    query_kind = "instrument-only" if instrument_only else "instrument-and-effect"
    fig.suptitle(title, fontsize=18, weight="bold", y=0.96)
    fig.text(0.5, 0.90, f"Average across {query_count} {query_kind} queries · k shown on a log scale",
             ha="center", fontsize=11, color="#444c59")
    for column, scope in enumerate(results):
        max_k = len(results[scope]["clap"]["k"])
        ticks = sorted({k for k in (1, 5, 10, 32, 64, 160, 320) if k < max_k} | {max_k})
        axes[0, column].set_title(SCOPES[scope], fontsize=11, weight="bold", pad=11)
        for row, (metric, label) in enumerate(metrics):
            ax = axes[row, column]
            for method, (name, color, style) in STYLES.items():
                data = results[scope][method]
                ax.plot(data["k"], data[metric], style, label=name, color=color,
                        linewidth=2 if method == "clap" else 1.6)
            ax.set_xscale("log")
            ax.set_xlim(1, max_k)
            ax.set_xticks(ticks, [str(k) for k in ticks])
            ax.xaxis.set_minor_locator(NullLocator())
            ax.set_ylim(-0.015, 1.03)
            ax.set_yticks(np.linspace(0, 1, 6))
            ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
            ax.axvline(5, color="#a7afba", linewidth=0.9, zorder=0)
            ax.grid(axis="y", color="#e1e5ea", linewidth=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            if column == 0:
                ax.set_ylabel(label, fontsize=11)
        axes[-1, column].set_xlabel("Number of results examined (k)", fontsize=11)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.045),
               ncol=3 if instrument_only else len(STYLES), frameon=False, fontsize=10)
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)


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
