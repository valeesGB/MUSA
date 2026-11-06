#!/usr/bin/env python3
"""Aggregate and analyze double-blind human listening session outcomes."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import sys
from typing import Dict, List


def mean_std(values: List[float]) -> tuple[float, float]:
    if not values:
        return 0.0, 0.0
    m = sum(values) / len(values)
    variance = sum((x - m) ** 2 for x in values) / len(values) if len(values) > 1 else 0.0
    return m, math.sqrt(variance)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sessions-dir",
        type=Path,
        default=Path("output/listening_sessions"),
        help="Directory containing completed session JSON files",
    )
    parser.add_argument(
        "--output-report",
        type=Path,
        help="Optional path to write markdown summary report",
    )
    parser.add_argument(
        "--format",
        choices=["text", "markdown", "json"],
        default="text",
        help="Display format",
    )
    args = parser.parse_args()

    sessions_dir = args.sessions_dir.resolve()
    if not sessions_dir.is_dir():
        print(f"Directory {sessions_dir} does not exist.", file=sys.stderr)
        return 1

    session_files = sorted(
        p for p in sessions_dir.glob("*.json") if not p.name.startswith(".")
    )

    if not session_files:
        print(f"No completed listening session files found in {sessions_dir}.")
        print("Run `python scripts/run_listening_test.py` to collect listening assessments.")
        return 0

    sessions = []
    for sf in session_files:
        try:
            data = json.loads(sf.read_text())
            if "session_id" in data and "trials" in data:
                sessions.append(data)
        except Exception as e:
            print(f"Warning: could not read {sf}: {e}", file=sys.stderr)

    total_sessions = len(sessions)
    total_evaluators = len({s.get("evaluator_id", "anonymous") for s in sessions})

    # Metrics storage: config -> criteria -> list of scores
    configs = ["A", "B", "D"]
    criteria = ["semantic_match", "musical_fit", "production_usability"]
    scores: Dict[str, Dict[str, List[int]]] = {
        c: {crit: [] for crit in criteria} for c in configs
    }

    # Preferences: config -> count
    pref_counts: Dict[str, int] = defaultdict(int)
    total_trials = 0

    # Category breakdown: category -> config -> criteria -> list of scores
    cat_scores: Dict[str, Dict[str, Dict[str, List[int]]]] = defaultdict(
        lambda: {c: {crit: [] for crit in criteria} for c in configs}
    )

    for session in sessions:
        for trial in session.get("trials", []):
            total_trials += 1
            cat = trial.get("category", "general")
            pref_conf = trial.get("preferred_configuration")
            if pref_conf in configs:
                pref_counts[pref_conf] += 1

            ratings = trial.get("ratings", {})
            for conf, r in ratings.items():
                if conf in configs:
                    for crit in criteria:
                        val = r.get(crit)
                        if val is not None:
                            scores[conf][crit].append(val)
                            cat_scores[cat][conf][crit].append(val)

    # Formulate summary structure
    summary = {
        "total_sessions": total_sessions,
        "total_evaluators": total_evaluators,
        "total_trials_evaluated": total_trials,
        "configurations": {},
        "preferences": {},
        "categories": {},
    }

    for conf in configs:
        summary["configurations"][conf] = {}
        for crit in criteria:
            m, s = mean_std(scores[conf][crit])
            summary["configurations"][conf][crit] = {
                "mean": round(m, 2),
                "std": round(s, 2),
                "count": len(scores[conf][crit]),
            }

    for conf in configs:
        win_count = pref_counts[conf]
        share = (win_count / total_trials * 100) if total_trials > 0 else 0.0
        summary["preferences"][conf] = {
            "wins": win_count,
            "share_percent": round(share, 1),
        }

    for cat, cdata in cat_scores.items():
        summary["categories"][cat] = {}
        for conf in configs:
            summary["categories"][cat][conf] = {}
            for crit in criteria:
                m, s = mean_std(cdata[conf][crit])
                summary["categories"][cat][conf][crit] = {
                    "mean": round(m, 2),
                    "std": round(s, 2),
                }

    if args.format == "json":
        print(json.dumps(summary, indent=2))
        return 0

    # Text / Markdown formatting
    lines = []
    lines.append("# MUSA Double-Blind Listening Evaluation Analysis")
    lines.append("")
    lines.append(f"- **Evaluated Sessions**: {total_sessions}")
    lines.append(f"- **Distinct Evaluators**: {total_evaluators}")
    lines.append(f"- **Total Trials Judged**: {total_trials}")
    lines.append("")
    lines.append("## 1. Overall Mean Opinion Scores (1–5 Likert)")
    lines.append("")
    lines.append("| Configuration | Description | Semantic Match (Mean ± SD) | Musical Fit (Mean ± SD) | Production Usability (Mean ± SD) | Preferred Win Share |")
    lines.append("|---|---|---|---|---|---|")

    desc_map = {
        "A": "Dense text-only (unconstrained)",
        "B": "Metadata baseline (no text, ID order)",
        "D": "Full Multimodal Hybrid (BM25 + CLAP + Filters)",
    }

    for conf in configs:
        c_stats = summary["configurations"][conf]
        sem = f"{c_stats['semantic_match']['mean']:.2f} ± {c_stats['semantic_match']['std']:.2f}"
        mus = f"{c_stats['musical_fit']['mean']:.2f} ± {c_stats['musical_fit']['std']:.2f}"
        usa = f"{c_stats['production_usability']['mean']:.2f} ± {c_stats['production_usability']['std']:.2f}"
        pref = f"{summary['preferences'][conf]['share_percent']:.1f}% ({summary['preferences'][conf]['wins']}/{total_trials})"
        lines.append(f"| **Config {conf}** | {desc_map[conf]} | {sem} | {mus} | {usa} | {pref} |")

    lines.append("")
    lines.append("## 2. Category Breakdown (Semantic Match / Musical Fit)")
    lines.append("")
    lines.append("| Category | Config A (Sem / Mus) | Config B (Sem / Mus) | Config D (Sem / Mus) |")
    lines.append("|---|---|---|---|")
    for cat in sorted(summary["categories"]):
        c_cat = summary["categories"][cat]
        a_str = f"{c_cat['A']['semantic_match']['mean']:.2f} / {c_cat['A']['musical_fit']['mean']:.2f}"
        b_str = f"{c_cat['B']['semantic_match']['mean']:.2f} / {c_cat['B']['musical_fit']['mean']:.2f}"
        d_str = f"{c_cat['D']['semantic_match']['mean']:.2f} / {c_cat['D']['musical_fit']['mean']:.2f}"
        lines.append(f"| `{cat}` | {a_str} | {b_str} | **{d_str}** |")

    report_content = "\n".join(lines) + "\n"

    if args.output_report:
        args.output_report.parent.mkdir(parents=True, exist_ok=True)
        args.output_report.write_text(report_content)
        print(f"Report written to {args.output_report}")

    print(report_content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
