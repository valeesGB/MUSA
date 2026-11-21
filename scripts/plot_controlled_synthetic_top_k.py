"""Plot Hit@k, Precision@k, and Recall@k by depth from saved RM-007 rankings."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from musa.generated.controlled_synthetic import matches_query
from musa.generated.controlled_synthetic_metrics import CUTOFFS, METHODS
from scripts.evaluate_controlled_synthetic import inputs
from scripts.plot_retrieval_depth import top_k

STYLES = {
    "clap": ("CLAP", "#1565a6", "-"),
    "mulan": ("MuQ-MuLan Large", "#b74614", "-"),
    "clamp3": ("CLaMP 3 SAAS", "#087b65", "-"),
    "random": ("Seeded random", "#586170", "--"),
    "metadata": ("Exact recipe labels", "#7750a2", ":"),
}
SCOPES = {
    "full": "Full held-out catalog (250 clips, 2 matches/query)",
    "effect_only": "Matched dry profile (10 clips, effect-only)",
}


def curves(corpus: Path, evidence: Path):
    receipt, _, queries, _, held_out, _ = inputs(corpus)
    saved = json.loads((evidence / "metrics.json").read_bytes())
    if saved["receipt"] != receipt:
        raise ValueError("metrics bind a different audited RM-007 corpus")

    requests = [row.request for row in held_out.values()]
    results = {scope: {} for scope in SCOPES}
    for method in METHODS:
        path = evidence / f"{method}.json.gz"
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != saved["rankings_sha256"][method]:
            raise ValueError(f"{method}: ranking checksum mismatch")
        rows = json.loads(gzip.decompress(raw))["rankings"]
        full_rel, effect_rel = [], []
        for query in queries:
            ordered = [requests[idx] for idx in rows[query.query_id]["order"]]
            full_rel.append([matches_query(query, req) for req in ordered])
            effect_rel.append([matches_query(query, req) for req in ordered if req.profile_id == query.profile_id])
        results["full"][method] = top_k(full_rel)
        results["effect_only"][method] = top_k(effect_rel)
    return results, len(queries)


def plot(results, query_count: int, output: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator, PercentFormatter

    metrics = (("hit_rate", "Hit@k"), ("precision", "Precision@k"), ("recall", "Recall@k"))
    fig, axes = plt.subplots(len(metrics), len(results), figsize=(11.5, 9.7), sharex="col", sharey=True, squeeze=False)
    fig.subplots_adjust(left=0.09, right=0.97, bottom=0.14, top=0.86, wspace=0.15, hspace=0.18)
    fig.suptitle("RM-007 Controlled Synthetic Retrieval by Depth", fontsize=17, weight="bold", y=0.96)
    fig.text(
        0.5,
        0.90,
        f"Average across {query_count} canonical prompts · cutoffs k = 1, 5, 10 marked · recipe-defined relevance",
        ha="center",
        fontsize=10.5,
        color="#444c59",
    )

    ticks_by_scope = {
        "full": (1, 5, 10, 25, 50, 100, 250),
        "effect_only": (1, 2, 5, 10),
    }

    for col, scope in enumerate(results):
        max_k = len(next(iter(results[scope].values()))["k"])
        axis_ticks = sorted({k for k in ticks_by_scope[scope] if k <= max_k})
        axes[0, col].set_title(SCOPES[scope], fontsize=11, weight="bold", pad=11)
        for row, (metric, label) in enumerate(metrics):
            ax = axes[row, col]
            for method, (name, color, style) in STYLES.items():
                data = results[scope][method]
                ax.plot(
                    data["k"],
                    data[metric],
                    style,
                    label=name,
                    color=color,
                    linewidth=2.0 if method == "clap" else 1.6,
                )
            for cutoff in CUTOFFS:
                if cutoff <= max_k:
                    ax.axvline(cutoff, color="#a7afba", linestyle=":", linewidth=1.0, zorder=0)
            ax.set_xscale("log")
            ax.set_xlim(1, max_k)
            ax.set_xticks(axis_ticks, [str(k) for k in axis_ticks])
            ax.xaxis.set_minor_locator(NullLocator())
            ax.set_ylim(-0.015, 1.03)
            ax.set_yticks(np.linspace(0, 1, 6))
            ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
            ax.grid(axis="y", color="#e1e5ea", linewidth=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            if col == 0:
                ax.set_ylabel(label, fontsize=11)
        axes[-1, col].set_xlabel("Number of results examined (k)", fontsize=11)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.045), ncol=len(STYLES), frameon=False, fontsize=10)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)


def plot_partial_attributes(corpus: Path, evidence: Path, output: Path, *, k: int = 10):
    """Plot Hit@k partial-attribute decomposition from verified metrics.json (no inference)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    receipt, _, queries, _, _, _ = inputs(corpus)
    saved = json.loads((evidence / "metrics.json").read_bytes())
    if saved["receipt"] != receipt:
        raise ValueError("metrics bind a different audited RM-007 corpus")

    plot_methods = ("clap", "mulan", "clamp3", "random")
    panels = (
        (
            f"Universal attribute funnel (N = {len(queries)} queries)",
            (
                ("instrument", "Instrument"),
                ("form", "Form\n(loop/one-shot)"),
                ("instrument_and_form", "Inst + Form"),
                ("dry_profile", "Exact dry\nprofile"),
                ("effect", "Effect"),
                ("exact", "Exact\n(ALL)"),
            ),
        ),
        (
            "Applicable-subset musical attributes",
            (
                ("tempo", "Tempo\n(loops, N=65)"),
                ("groove", "Groove\n(loops, N=65)"),
                ("key", "Key\n(melodic, N=40)"),
                ("pitch", "Pitch/voice\n(shots, N=60)"),
            ),
        ),
    )

    fig, axes = plt.subplots(
        1, 2, figsize=(12.2, 5.2), sharey=True, gridspec_kw={"width_ratios": [1.55, 1.0]}
    )
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.22, top=0.80, wspace=0.10)
    fig.suptitle(f"RM-007 Partial-Attribute Hit@{k} Decomposition", fontsize=16, weight="bold", y=0.95)
    fig.text(
        0.5,
        0.875,
        "Share of applicable queries with >=1 attribute match in top 10 · recipe-defined relevance (exact ceiling = 100%)",
        ha="center",
        fontsize=10.0,
        color="#444c59",
    )

    bar_w = 0.19
    offsets = np.linspace(-1.5 * bar_w, 1.5 * bar_w, len(plot_methods))
    for col, (panel_title, specs) in enumerate(panels):
        ax = axes[col]
        x = np.arange(len(specs))
        for idx, method in enumerate(plot_methods):
            name, color, _ = STYLES[method]
            pa = saved["results"][method]["partial_attributes"][str(k)]
            vals = [pa[key]["hit_rate"] for key, _ in specs]
            bars = ax.bar(
                x + offsets[idx],
                vals,
                width=bar_w,
                label=name if col == 0 else None,
                color=color,
                alpha=0.88 if method != "random" else 0.55,
                edgecolor="white",
                linewidth=0.6,
            )
            if method == "clap":
                for bar, val in zip(bars, vals, strict=True):
                    ax.text(
                        bar.get_x() + bar.get_width() / 2.0,
                        min(1.02, val + 0.015),
                        f"{val * 100:.0f}%",
                        ha="center",
                        va="bottom",
                        fontsize=7.8,
                        color=color,
                        weight="bold",
                    )
        ax.set_title(panel_title, fontsize=11, weight="bold", pad=10)
        ax.set_xticks(x, [label for _, label in specs], fontsize=9.2)
        ax.set_ylim(0.0, 1.09)
        ax.set_yticks(np.linspace(0, 1, 6))
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.grid(axis="y", color="#e1e5ea", linewidth=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        if col == 0:
            ax.set_ylabel(f"Hit@{k}", fontsize=11)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.03), ncol=len(plot_methods), frameon=False, fontsize=10)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path, help="Audited local or portable RM-007 corpus directory")
    parser.add_argument("evidence", type=Path, help="Directory with saved rankings and metrics.json")
    parser.add_argument("output", type=Path, help="Destination PNG path for depth curves")
    parser.add_argument("--partial-output", type=Path, help="Optional destination PNG for Hit@10 partial-attribute chart.")
    args = parser.parse_args(argv)
    results, query_count = curves(args.corpus.resolve(), args.evidence.resolve())
    plot(results, query_count, args.output.resolve())
    if args.partial_output:
        plot_partial_attributes(args.corpus.resolve(), args.evidence.resolve(), args.partial_output.resolve())


if __name__ == "__main__":
    main()
