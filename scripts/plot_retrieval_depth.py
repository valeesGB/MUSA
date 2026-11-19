"""Calculate and plot retrieval metrics at every ranking depth."""

import numpy as np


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


def plot_depth(results, output, *, title, subtitle, scopes, styles, ticks):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import NullLocator, PercentFormatter

    metrics = (("hit_rate", "Hit@k"), ("precision", "Precision@k"), ("recall", "Recall@k"))
    width = 8 if len(results) == 1 else 11
    fig, axes = plt.subplots(len(metrics), len(results), figsize=(width, 9.7),
                             sharex="col", sharey=True, squeeze=False)
    fig.subplots_adjust(left=0.10, right=0.97, bottom=0.14, top=0.86, wspace=0.15, hspace=0.18)
    fig.suptitle(title, fontsize=18, weight="bold", y=0.96)
    fig.text(0.5, 0.90, subtitle,
             ha="center", fontsize=11, color="#444c59")
    for column, scope in enumerate(results):
        max_k = len(next(iter(results[scope].values()))["k"])
        axis_ticks = sorted({k for k in ticks if k < max_k} | {max_k})
        axes[0, column].set_title(scopes[scope], fontsize=11, weight="bold", pad=11)
        for row, (metric, label) in enumerate(metrics):
            ax = axes[row, column]
            for method, (name, color, style) in styles.items():
                data = results[scope][method]
                ax.plot(data["k"], data[metric], style, label=name, color=color,
                        linewidth=2 if method == "clap" else 1.6)
            ax.set_xscale("log")
            ax.set_xlim(1, max_k)
            ax.set_xticks(axis_ticks, [str(k) for k in axis_ticks])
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
               ncol=min(3, len(styles)) if len(results) == 1 else len(styles), frameon=False, fontsize=10)
    fig.savefig(output, dpi=160, facecolor="white")
    plt.close(fig)
