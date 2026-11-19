"""Rank the RM-006 corpus or replay checksummed rankings without models or WAVs."""

import argparse
from contextlib import contextmanager
import gzip
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import time

import numpy as np

from musa.generated.instrument_effect import load_protocol
from musa.generated.instrument_effect_corpus import audit, read_ledger
from musa.generated.instrument_effect_metrics import (
    METHODS, MODELS, measure, paired_differences, ranked, reference_scores,
)
from musa.generated.runner import durable
from musa.retrieval.contracts.artifacts import file_hash
from scripts.evaluate_instrument_pilot import encode
from scripts.generate_instrument_pilot import REPO, verify_audio


def inputs(root):
    digest, settings, plan, queries = load_protocol(REPO)
    ledger_path = root / "ledger.json"
    audit_path = root / "audit.json"
    ledger = read_ledger(ledger_path, digest, plan)
    saved_audit = json.loads(audit_path.read_bytes())
    expected = audit(ledger, ledger_path, saved_audit["gate_findings"]["hash_failures"])
    if saved_audit != expected or not expected["eligible_for_scoring"]:
        raise ValueError("corpus audit disagrees with the ledger or blocks aggregate scoring")

    development = {}
    held_out = {}
    for row in ledger.attempts:
        if row.clip:
            if row.request.split == "development":
                development.setdefault((row.request.instrument_id, row.request.effect_id), row)
            else:
                held_out[row.clip.candidate_id] = row
    receipt = {"version": 1, "protocol_sha256": digest, "ledger_sha256": expected["ledger_sha256"],
               "audit_sha256": file_hash(audit_path)}
    return receipt, settings, queries, development, dict(sorted(held_out.items())), expected["coverage"]


def candidate_receipts(rows):
    return [[row.clip.candidate_id, row.clip.file.sha256] for row in rows]


def rankings(queries, ids, matrix):
    if matrix.shape != (len(ids), len(queries)) or not np.isfinite(matrix).all():
        raise ValueError("invalid score matrix")
    return {q.query_id: ranked(ids, column.tolist()) for q, column in zip(queries, matrix.T, strict=True)}


@contextmanager
def open_retriever(method, settings, assets, checkpoint):
    if any(os.environ.get(key) != "1" for key in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE")):
        raise ValueError("set HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1")
    import torch

    if torch.cuda.device_count() != settings["limits"]["gpu_count"] or torch.cuda.get_device_name() != "NVIDIA RTX A6000":
        raise ValueError("expose one RTX A6000 with CUDA_VISIBLE_DEVICES")
    runtime = {
        "python": platform.python_version(), "cuda": torch.version.cuda,
        "device": torch.cuda.get_device_name(),
        "packages": {name: importlib.metadata.version(name) for name in settings["models"][method]["packages"]},
    }
    if method == "clap":
        from musa.retrieval.clap import ClapEncoder

        encoder = ClapEncoder(checkpoint, device="cuda", configuration=settings["models"]["clap"])

        def score(audio, texts):
            vectors = np.stack([encode(encoder, data) for data in audio])
            return vectors @ encoder.text(texts).T

        yield score, {**runtime, "tokenizer_sha256": encoder.tokenizer_fingerprint}
    else:
        from scripts.instrument_alternative_models import open_model

        with open_model(method, assets) as model:
            # The two free-text adapters ignore the first tuple element.
            # Pass no query or target identifiers to them.
            yield lambda audio, texts: model(audio, [(None, text) for text in texts]), runtime


def run_model(method, root, assets, checkpoint, receipt, settings, queries, development, held_out):
    start = time.monotonic()
    expected = {(q.instrument_id, q.effect_id) for q in queries if q.effect_id is not None}
    if set(development) != expected:
        raise ValueError("development smoke requires usable audio in all instrument/effect cells")
    smoke = candidate_receipts(development.values())
    catalog = candidate_receipts(held_out.values())
    texts = [q.text for q in queries]

    with open_retriever(method, settings, assets, checkpoint) as (score, runtime):
        def infer(rows):
            return score((verify_audio(root, row.clip) for row in rows), texts)

        smoke_rankings = rankings(queries, [cid for cid, _ in smoke], infer(development.values()))
        print(f"{method}: development smoke passed on {len(smoke)} clips", flush=True)
        rows = rankings(queries, list(held_out), infer(held_out.values()))
    elapsed = time.monotonic() - start
    if elapsed >= settings["limits"]["retrieval_wall_seconds_per_model"]:
        raise TimeoutError("model exceeded its frozen time budget")
    return {
        "receipt": receipt, "method": method, "runtime": runtime,
        "wall_seconds": elapsed, "development_smoke": smoke, "development_rankings": smoke_rankings,
        "catalog": catalog, "rankings": rows,
    }


def reference(method, receipt, settings, queries, held_out):
    ids = list(held_out)
    requests = [row.request for row in held_out.values()]
    return {
        "receipt": receipt, "method": method, "catalog": candidate_receipts(held_out.values()),
        "rankings": {q.query_id: ranked(ids, reference_scores(
            method, ids, requests, q, settings["retrieval"]["random_seed"],
        )) for q in queries},
    }


def validate_rankings(rows, queries, ids, method):
    if rows.keys() != {q.query_id for q in queries}:
        raise ValueError(f"{method}: incomplete query coverage")
    if any(row != ranked(ids, row["scores"]) for row in rows.values()):
        raise ValueError(f"{method}: stored ranking disagrees with scores")


def report(directory, receipt, settings, queries, development, held_out, coverage):
    results, hashes = {}, {}
    ids = list(held_out)
    catalog = candidate_receipts(held_out.values())
    smoke = candidate_receipts(development.values())
    requests = [row.request for row in held_out.values()]
    for method in METHODS:
        path = directory / f"{method}.json.gz"
        data = json.loads(gzip.decompress(path.read_bytes()))
        if data["receipt"] != receipt or data["method"] != method or data["catalog"] != catalog:
            raise ValueError(f"{method}: ranking catalog or receipt mismatch")
        rows = data["rankings"]
        if method in MODELS:
            if len(smoke) != len(settings["targets"]) * len(settings["effects"]) or data["development_smoke"] != smoke:
                raise ValueError(f"{method}: missing or incorrect development smoke")
            if not 0 < data["wall_seconds"] < settings["limits"]["retrieval_wall_seconds_per_model"]:
                raise ValueError(f"{method}: invalid runtime evidence")
            validate_rankings(data["development_rankings"], queries, [cid for cid, _ in smoke], method)
            validate_rankings(rows, queries, ids, method)
        elif data != reference(method, receipt, settings, queries, held_out):
            raise ValueError(f"{method}: incorrect reference ranking")
        hashes[method] = file_hash(path)
        results[method] = measure(rows, queries, requests, settings["effects"],
                                  settings["splits"]["held-out"], settings["retrieval"]["k"])
    return {"receipt": receipt, "rankings_sha256": hashes, "held_out_clips": len(ids),
            "queries": len(queries), "coverage": coverage, "results": results,
            "paired_differences": paired_differences(results, queries)}


def save_rankings(directory, method, data):
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    durable(directory / f"{method}.json.gz", gzip.compress(payload, mtime=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Directory with ledger.json and audit.json")
    parser.add_argument("output", type=Path, help="Ranking and metrics directory")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--run", choices=MODELS)
    action.add_argument("--write-report", action="store_true")
    parser.add_argument("--assets", type=Path, default=REPO / "data/models/rm005")
    parser.add_argument("--checkpoint", type=Path, default=REPO / "data/models/clap/music_audioset_epoch_15_esc_90.14.pt")
    args = parser.parse_args()
    root = args.root.resolve()
    receipt, settings, queries, development, held_out, coverage = inputs(root)
    if args.run:
        evidence = run_model(args.run, root, args.assets.resolve(), args.checkpoint.resolve(),
                             receipt, settings, queries, development, held_out)
        save_rankings(args.output, args.run, evidence)
        return
    if args.write_report:
        for method in ("random", "metadata"):
            save_rankings(args.output, method, reference(method, receipt, settings, queries, held_out))
    result = report(args.output, receipt, settings, queries, development, held_out, coverage)
    path = args.output / "metrics.json"
    if args.write_report:
        durable(path, (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    elif json.loads(path.read_bytes()) != result:
        raise ValueError("saved metrics do not match replay")
    print(json.dumps({method: value["macro"] for method, value in result["results"].items()}, indent=2))


if __name__ == "__main__":
    main()
