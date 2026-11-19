"""Run or replay RM-005 retrieval on the frozen pilot."""

import argparse
import json
from pathlib import Path
from statistics import mean
import time
from typing import Literal

import numpy as np

from musa.generated.instrument import PILOT, PROTOCOLS, AudioInput, Ranking, load_ledger, load_protocol
from musa.generated.runner import durable
from musa.retrieval.contracts.artifacts import file_hash
from scripts.evaluate_instrument_pilot import inputs, metrics, score_order, summary
from scripts.generate_instrument_pilot import REPO, verify_audio

MODELS = ("mulan", "clamp3", "panns")
BASELINE = REPO / "docs/experiments/artifacts/single-instrument-v1"
PINS = REPO / "requirements/rm005/models.json"
TAG_INDICES = {
    "piano-1": 153, "piano-2": 153, "piano-3": 153,
    "acoustic-drums-1": 162, "acoustic-drums-2": 162, "acoustic-drums-3": 162,
    "electric-bass-1": 142, "electric-bass-2": 142, "electric-bass-3": 142,
    "acoustic-guitar-1": 143, "acoustic-guitar-2": 143, "acoustic-guitar-3": 143,
}
METRICS = ("precision", "recall", "average_precision")


class AlternativeRanking(Ranking):
    method: Literal["mulan", "clamp3", "panns"]


def make_rankings(method, clips, queries, scores):
    rows = []
    if scores.shape != (len(clips), len(queries)) or not np.isfinite(scores).all():
        raise ValueError("invalid score matrix")
    for query, column in zip(queries, scores.T, strict=True):
        ordered = score_order(clips, column.tolist())
        rows.append(AlternativeRanking(
            method=method, query_id=query.query_id,
            candidates=[AudioInput(candidate_id=cid, audio_sha256=clips[cid].file.sha256)
                        for cid, _ in ordered],
            scores=[score for _, score in ordered],
        ))
    return rows


def validate_rankings(rows, method, queries, clips):
    expected = {query.query_id for query in queries}
    if (len(rows) != len(expected) or {row.query_id for row in rows} != expected
            or any(row.method != method for row in rows)):
        raise ValueError("incomplete or duplicate ranking coverage")
    tags = {}
    expected_hashes = {cid: clip.file.sha256 for cid, clip in clips.items()}
    for row in rows:
        if {item.candidate_id: item.audio_sha256 for item in row.candidates} != expected_hashes:
            raise ValueError("ranking candidate/hash join mismatch")
        ids = [item.candidate_id for item in row.candidates]
        pairs = list(zip(ids, row.scores, strict=True))
        if pairs != score_order(ids, row.scores):
            raise ValueError("ranking disagrees with stored score order")
        if method == "panns" and tags.setdefault(TAG_INDICES[row.query_id], pairs) != pairs:
            raise ValueError("queries mapped to the same tag have different rankings")


def aggregate(rows, recall_cutoffs):
    return {
        **summary(rows),
        "average_precision": mean(row["average_precision"] for row in rows),
        **{f"recall_at_{n}": mean(row[f"recall_at_{n}"] for row in rows) for n in recall_cutoffs},
    }


def measure(rows, queries, truth, k, recall_cutoffs=()):
    targets = {query.query_id: query.instrument_id for query in queries}
    per_query = {}
    for row in rows:
        target = targets[row.query_id]
        positives = sum(label == target for label in truth.values())
        hits = 0
        precisions = []
        relevant_ranks = []
        for rank, item in enumerate(row.candidates, start=1):
            if truth[item.candidate_id] == target:
                hits += 1
                precisions.append(hits / rank)
                relevant_ranks.append(rank)
        top_hits = sum(rank <= k for rank in relevant_ranks)
        per_query[row.query_id] = {
            "precision": top_hits / k, "recall": top_hits / positives,
            "average_precision": sum(precisions) / positives,
            **{f"recall_at_{n}": sum(rank <= n for rank in relevant_ranks) / positives
               for n in recall_cutoffs},
        }
    classes = {
        target: aggregate([per_query[qid] for qid in targets if targets[qid] == target], recall_cutoffs)
        for target in sorted(set(targets.values()))
    }
    return {"by_query": per_query, "by_instrument": classes, "macro": aggregate(classes.values(), recall_cutoffs)}


def read_rankings(directory, receipt, options, queries, clips, truth, baseline=BASELINE):
    baseline_path = baseline / "rankings.json"
    original = json.loads(baseline_path.read_bytes())
    if original["receipt"] != receipt:
        raise ValueError("baseline binds a different pilot")
    baseline_rows = [Ranking(**row) for row in original["rankings"]]
    replay = {"receipt": receipt, "rankings_sha256": file_hash(baseline_path),
              **metrics(baseline_rows, options, queries, clips, truth)}
    if replay != json.loads((baseline / "retrieval.json").read_bytes()):
        raise ValueError("frozen baseline metrics disagree with replay")

    rankings = {method: [row for row in baseline_rows if row.method == method]
                for method in ("clap", "metadata", "random")}
    hashes = {"baseline": file_hash(baseline_path)}
    model_pins = file_hash(PINS)
    for method in MODELS:
        path = directory / f"{method}.json"
        if not path.exists():
            continue
        evidence = json.loads(path.read_bytes())
        if (evidence["receipt"] != receipt or evidence["model_pins_sha256"] != model_pins
                or evidence["runtime_lock_sha256"] != file_hash(PINS.with_name(f"{method}.lock"))):
            raise ValueError("alternative binds a different pilot or model manifest")
        rows = [AlternativeRanking(**row) for row in evidence["rankings"]]
        validate_rankings(rows, method, queries, clips)
        rankings[method] = rows
        hashes[method] = file_hash(path)

    return rankings, hashes, model_pins


def report(directory, receipt, options, queries, clips, truth, baseline=BASELINE):
    rankings, hashes, model_pins = read_rankings(
        directory, receipt, options, queries, clips, truth, baseline,
    )
    cutoffs = options.get("additional_recall_cutoffs", ())
    results = {method: measure(rows, queries, truth, options["k"], cutoffs)
               for method, rows in rankings.items()}
    paired = {}
    names = (*METRICS, *(f"recall_at_{n}" for n in cutoffs))
    for method in sorted(results.keys() - {"clap"}):
        current = results[method]
        control = results["clap"]

        def difference(row, reference):
            return {metric: row[metric] - reference[metric] for metric in names}

        paired[method] = {
            level: {key: difference(row, control[level][key]) for key, row in current[level].items()}
            for level in ("by_query", "by_instrument")
        }
        paired[method]["macro"] = difference(current["macro"], control["macro"])
    return {"receipt": receipt, "rankings_sha256": hashes, "model_pins_sha256": model_pins,
            "k": options["k"], "candidates": len(clips), "results": results,
            "paired_vs_clap": paired}


def save(path, data, *, compact=False):
    durable(path, (json.dumps(data, sort_keys=True, indent=None if compact else 2,
                              allow_nan=False) + "\n").encode())


def run(method, root, assets, receipt, queries, clips, directory, protocol=PILOT):
    from scripts.instrument_alternative_models import open_model

    started = time.monotonic()
    root = root.resolve()

    development = {}
    for row in load_ledger(root, REPO, protocol).attempts:
        if row.clip and row.request.split == "development":
            development.setdefault(row.request.instrument_id, row.clip)
    if development.keys() != {query.instrument_id for query in queries}:
        raise ValueError("development smoke test needs a clip per class")
    _, _, plan, expected_queries = load_protocol(REPO, protocol)
    if len(clips) != sum(row.split == "held-out" for row in plan) or queries != expected_queries:
        raise ValueError("expected all held-out clips and frozen queries")

    with open_model(method, assets) as model:
        def score(candidates):
            audio = (verify_audio(root, clip) for clip in candidates.values())
            return model(audio, [(query.query_id, query.text) for query in queries])

        smoke = {clip.candidate_id: clip for clip in development.values()}
        smoke_rows = make_rankings(method, smoke, queries, score(smoke))
        validate_rankings(smoke_rows, method, queries, smoke)
        print(f"{method}: development smoke passed on four clips", flush=True)
        rows = make_rankings(method, clips, queries, score(clips))

    validate_rankings(rows, method, queries, clips)
    save(directory / f"{method}.json", {
        "receipt": receipt, "model_pins_sha256": file_hash(PINS),
        "runtime_lock_sha256": file_hash(PINS.with_name(f"{method}.lock")),
        "device": "NVIDIA RTX A6000",
        "wall_seconds": round(time.monotonic() - started, 3),
        "smoke": [item.model_dump() for item in smoke_rows[0].candidates],
        "rankings": [row.model_dump() for row in rows],
    }, compact=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--run", choices=MODELS)
    parser.add_argument("--assets", type=Path, default=REPO / "data/models/rm005")
    parser.add_argument("--write-report", action="store_true")
    parser.add_argument("--protocol", choices=PROTOCOLS, default=PILOT)
    args = parser.parse_args()
    receipt, options, queries, clips, truth = inputs(
        args.root, verify_files=False, protocol=args.protocol)
    if args.run or args.write_report:
        args.output.mkdir(parents=True, exist_ok=True)
    if args.run:
        run(args.run, args.root, args.assets.resolve(), receipt, queries, clips, args.output, args.protocol)
        return
    baseline = BASELINE if args.protocol == PILOT else args.root
    results = report(args.output, receipt, options, queries, clips, truth, baseline)
    destination = args.output / "metrics.json"
    if args.write_report:
        save(destination, results)
    elif json.loads(destination.read_bytes()) != results:
        raise ValueError("saved metrics disagree with replay")
    print(json.dumps({method: result["macro"] for method, result in results["results"].items()},
                     indent=2))


if __name__ == "__main__":
    main()
