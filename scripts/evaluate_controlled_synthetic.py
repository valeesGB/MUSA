"""Rank the RM-007 corpus or replay checksummed rankings without models or WAVs."""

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

from musa.generated.controlled_synthetic import EFFECT_PHRASES, load_protocol
from musa.generated.controlled_synthetic_corpus import audit, read_ledger
from musa.generated.controlled_synthetic_metrics import (
    CUTOFFS,
    METHODS,
    MODELS,
    measure,
    paired_differences,
    ranked,
    reference_scores,
)
from musa.generated.runner import durable
from musa.retrieval.contracts.artifacts import file_hash
from scripts.evaluate_instrument_pilot import encode
from scripts.generate_instrument_pilot import REPO, verify_audio


def inputs(root: Path):
    digest, settings, _, _, plan, queries = load_protocol(REPO)
    ledger_path = root / "ledger.json"
    audit_path = root / "audit.json"
    ledger = read_ledger(ledger_path, digest, plan)
    saved_audit = json.loads(audit_path.read_bytes())
    expected = audit(
        ledger,
        ledger_path,
        saved_audit["gate_findings"]["hash_failures"],
        dev_rerender_verified=saved_audit["dev_rerender_verified"],
        effect_fixtures_verified=saved_audit["effect_fixtures_verified"],
    )
    if saved_audit != expected or not expected["eligible_for_scoring"]:
        raise ValueError("RM-007 corpus audit disagrees with ledger or blocks aggregate scoring")

    development = {}
    held_out = {}
    for row in ledger.attempts:
        if row.clip:
            if row.request.split == "development":
                development[row.clip.candidate_id] = row
            else:
                held_out[row.clip.candidate_id] = row

    receipt = {
        "version": 1,
        "protocol_sha256": digest,
        "ledger_sha256": expected["ledger_sha256"],
        "audit_sha256": file_hash(audit_path),
    }
    return (
        receipt,
        settings,
        queries,
        dict(sorted(development.items())),
        dict(sorted(held_out.items())),
        expected["coverage"],
    )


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

    if not torch.cuda.is_available() or torch.cuda.device_count() != 1:
        raise ValueError("expose one CUDA GPU with CUDA_VISIBLE_DEVICES")
    runtime = {
        "python": platform.python_version(),
        "cuda": torch.version.cuda,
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

        with open_model(method, assets, require_gpu_name=None) as model:
            yield lambda audio, texts: model(audio, [(None, text) for text in texts]), runtime


def run_model(method, root, assets, checkpoint, receipt, settings, queries, development, held_out):
    start = time.monotonic()
    if len(development) != settings["limits"]["development_attempts"]:
        raise ValueError("development smoke requires all 125 usable development clips")
    smoke = candidate_receipts(development.values())
    catalog = candidate_receipts(held_out.values())
    texts = [q.text for q in queries]

    with open_retriever(method, settings, assets, checkpoint) as (score, runtime):
        def infer(rows):
            return score((verify_audio(root, row.clip) for row in rows), texts)

        smoke_rankings = rankings(queries, list(development), infer(development.values()))
        print(f"{method}: development smoke passed on {len(smoke)} clips", flush=True)
        rows = rankings(queries, list(held_out), infer(held_out.values()))

    elapsed = time.monotonic() - start
    if elapsed >= settings["limits"]["retrieval_wall_seconds_per_model"]:
        raise TimeoutError("model exceeded its frozen time budget")
    return {
        "receipt": receipt,
        "method": method,
        "runtime": runtime,
        "wall_seconds": elapsed,
        "development_smoke": smoke,
        "development_rankings": smoke_rankings,
        "catalog": catalog,
        "rankings": rows,
    }


def reference(method, receipt, settings, queries, held_out):
    ids = list(held_out)
    requests = [row.request for row in held_out.values()]
    seed = settings["scoring"]["random_seed"]
    return {
        "receipt": receipt,
        "method": method,
        "catalog": candidate_receipts(held_out.values()),
        "rankings": {
            q.query_id: ranked(ids, reference_scores(method, ids, requests, q, seed))
            for q in queries
        },
    }


def validate_rankings(rows, queries, ids, method):
    if rows.keys() != {q.query_id for q in queries}:
        raise ValueError(f"{method}: incomplete query coverage")
    if any(row != ranked(ids, row["scores"]) for row in rows.values()):
        raise ValueError(f"{method}: stored ranking disagrees with scores")


def report(directory: Path, receipt, settings, queries, development, held_out, coverage):
    results, hashes = {}, {}
    ids = list(held_out)
    catalog = candidate_receipts(held_out.values())
    smoke = candidate_receipts(development.values())
    requests = [row.request for row in held_out.values()]
    effects = tuple(EFFECT_PHRASES)
    seeds = settings["splits"]["held-out"]

    for method in METHODS:
        path = directory / f"{method}.json.gz"
        data = json.loads(gzip.decompress(path.read_bytes()))
        if data["receipt"] != receipt or data["method"] != method or data["catalog"] != catalog:
            raise ValueError(f"{method}: ranking catalog or receipt mismatch")
        rows = data["rankings"]
        if method in MODELS:
            if len(smoke) != settings["limits"]["development_attempts"] or data["development_smoke"] != smoke:
                raise ValueError(f"{method}: missing or incorrect development smoke")
            if not 0 < data["wall_seconds"] < settings["limits"]["retrieval_wall_seconds_per_model"]:
                raise ValueError(f"{method}: invalid runtime evidence")
            validate_rankings(data["development_rankings"], queries, list(development), method)
            validate_rankings(rows, queries, ids, method)
        elif data != reference(method, receipt, settings, queries, held_out):
            raise ValueError(f"{method}: incorrect reference ranking")

        hashes[method] = file_hash(path)
        results[method] = measure(
            rows,
            queries,
            requests,
            effects,
            seeds,
            cutoffs=CUTOFFS,
            expected_effect_pool=settings["scoring"]["expected_effect_only_pool_size"],
        )

    return {
        "receipt": receipt,
        "rankings_sha256": hashes,
        "held_out_clips": len(ids),
        "queries": len(queries),
        "coverage": coverage,
        "scope_disclaimer": settings["scoring"]["scope_disclaimer"],
        "results": results,
        "paired_differences": paired_differences(results, queries),
    }


def write_gz(path: Path, payload: object) -> None:
    raw = (json.dumps(payload, sort_keys=True) + "\n").encode("utf-8")
    durable(path, gzip.compress(raw, mtime=0))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path, help="Audited local or portable RM-007 corpus directory")
    parser.add_argument("output", type=Path, help="Ranking and report directory")
    parser.add_argument("--run", choices=MODELS, help="Run dev smoke and held-out inference for one model.")
    parser.add_argument("--run-references", action="store_true", help="Write random and metadata reference rankings.")
    parser.add_argument("--assets", type=Path, default=REPO / "data/models/rm005",
                        help="Local RM-005 model asset directory for mulan/clamp3.")
    parser.add_argument("--checkpoint", type=Path,
                        default=REPO / "data/models/clap/music_audioset_epoch_15_esc_90.14.pt",
                        help="Pinned CLAP checkpoint path.")
    parser.add_argument("--write-report", action="store_true",
                        help="Write reference rankings, metrics.json, and SHA256SUMS after all 3 models finish.")
    args = parser.parse_args(argv)

    corpus = args.corpus.resolve()
    out = args.output.resolve()
    receipt, settings, queries, development, held_out, coverage = inputs(corpus)

    if args.run:
        payload = run_model(args.run, corpus, args.assets, args.checkpoint, receipt, settings, queries, development, held_out)
        write_gz(out / f"{args.run}.json.gz", payload)
        print(json.dumps({"method": args.run, "wall_seconds": payload["wall_seconds"]}, indent=2))
        return

    if args.run_references:
        for method in ("random", "metadata"):
            write_gz(out / f"{method}.json.gz", reference(method, receipt, settings, queries, held_out))
        print(json.dumps({"references_written": ["random", "metadata"], "held_out_clips": len(held_out), "queries": len(queries)}, indent=2))
        return

    if args.write_report:
        for method in ("random", "metadata"):
            write_gz(out / f"{method}.json.gz", reference(method, receipt, settings, queries, held_out))
        summary = report(out, receipt, settings, queries, development, held_out, coverage)
        durable(out / "metrics.json", (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode("utf-8"))
        tracked = [f"{method}.json.gz" for method in METHODS] + ["metrics.json"]
        lines = []
        for name in tracked:
            target = out / name
            try:
                rel = target.relative_to(REPO.resolve()).as_posix()
            except ValueError:
                rel = name
            lines.append(f"{file_hash(target)}  {rel}")
        durable(out / "SHA256SUMS", ("\n".join(lines) + "\n").encode("utf-8"))
        print(json.dumps({"metrics_sha256": file_hash(out / "metrics.json"), "methods": list(METHODS)}, indent=2))
        return

    # Artifact-only replay verification (zero inference, zero WAV access).
    saved = json.loads((out / "metrics.json").read_bytes())
    replayed = report(out, receipt, settings, queries, development, held_out, coverage)
    if saved != replayed:
        raise ValueError("saved RM-007 metrics disagree with artifact-only replay")
    print(json.dumps({
        "replayed_ok": True,
        "held_out_clips": replayed["held_out_clips"],
        "queries": replayed["queries"],
        "methods": list(METHODS),
    }, indent=2))


if __name__ == "__main__":
    main()
