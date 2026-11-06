#!/usr/bin/env python3
"""Pre-compute top candidate loops for configurations A, B, and D on the listening suite."""
import argparse
import datetime
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from musa.evaluation.runner import execution, retrieve
from musa.retrieval.clap import ClapEncoder
from musa.retrieval.contracts import Query
from musa.retrieval.dense import DenseIndex
from musa.retrieval.engine import RetrievalEngine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--queries",
        type=Path,
        default=Path("benchmarks/v1/listening_queries.json"),
        help="Listening queries JSON",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("benchmarks/v1/listening_trials.json"),
        help="Output listening trials JSON",
    )
    parser.add_argument(
        "--bundle",
        type=Path,
        default=Path("data/processed/full_library_run/imported/dense"),
    )
    parser.add_argument("--audio-root", type=Path, default=Path("."))
    parser.add_argument(
        "--descriptor-manifest",
        type=Path,
        default=Path("data/processed/full_library_run/imported/acoustics/descriptors.manifest.json"),
    )
    parser.add_argument(
        "--descriptor-root",
        type=Path,
        default=Path("data/processed/full_library_run/imported/acoustics"),
    )
    parser.add_argument(
        "--descriptor-input-root",
        type=Path,
        default=Path("data/processed/full_library_run/imported/retrieval_contracts"),
    )
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=Path("data/models/clap/music_audioset_epoch_15_esc_90.14.pt"),
    )
    parser.add_argument(
        "--configurations",
        type=Path,
        default=Path("benchmarks/v1/configurations.json"),
    )
    parser.add_argument("--catalog", choices=["proxy", "full"], default="full")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    args = parser.parse_args()

    print(f"Loading queries from {args.queries}...")
    suite = json.loads(args.queries.read_text())
    configs = json.loads(args.configurations.read_text())["configurations"]

    print("Initializing CLAP encoder and RetrievalEngine...")
    encoder = ClapEncoder(args.checkpoint, device=args.device)
    engine = RetrievalEngine(
        args.bundle,
        args.audio_root,
        catalog=args.catalog,
        descriptor_manifest=args.descriptor_manifest,
        descriptor_root=args.descriptor_root,
        descriptor_input_root=args.descriptor_input_root,
        encoder=encoder,
    )
    engine.verify_encoder()

    dense_index = DenseIndex(args.bundle, args.audio_root, catalog=args.catalog)
    sample_map = {s.sample_id: s for s in engine.dense_index.samples}

    trials = []
    total = len(suite["queries"])
    print(f"Generating trials for {total} queries across configurations A, B, and D...")

    for i, item in enumerate(suite["queries"], 1):
        qid = item["id"]
        category = item["category"]
        description = item["description"]
        raw_query = item["query"]
        prompt = raw_query.get("text", description)
        original = Query.model_validate(raw_query)

        print(f"[{i}/{total}] Processing {qid}: '{prompt}'")
        q_vector = engine.encode_query(original)

        candidates = {}

        # 1. Configuration A: Pure dense text search (unconstrained)
        hits_a = dense_index.search(q_vector, top_k=1)
        if hits_a:
            top_a = hits_a[0]
            s = sample_map[top_a.sample_id]
            m = next(m for m in s.memberships if m.catalog == args.catalog)
            candidates["A"] = {
                "sample_id": top_a.sample_id,
                "audio_path": m.audio_path,
                "labels": {
                    "role": m.role,
                    "bpm": m.bpm,
                    "key": m.key,
                },
                "score": float(top_a.score),
            }

        # 2. Configuration B: Metadata-only baseline (ID order, no text)
        res_b = retrieve(engine, original, configs["B"], "B", vector=q_vector)
        if res_b["ids"]:
            bid = res_b["ids"][0]
            s = sample_map[bid]
            m = next(m for m in s.memberships if m.catalog == args.catalog)
            candidates["B"] = {
                "sample_id": bid,
                "audio_path": m.audio_path,
                "labels": {
                    "role": m.role,
                    "bpm": m.bpm,
                    "key": m.key,
                },
                "score": None,
            }

        # 3. Configuration D: Full hybrid multimodal (constraints + text + RRF)
        res_d = retrieve(engine, original, configs["D"], "D", vector=q_vector)
        if res_d["ids"]:
            did = res_d["ids"][0]
            s = sample_map[did]
            m = next(m for m in s.memberships if m.catalog == args.catalog)
            # Find fused score from response if available
            resp_hit = next(
                (r for r in res_d["response"]["results"] if r["sample_id"] == did),
                None,
            ) if res_d.get("response") else None
            candidates["D"] = {
                "sample_id": did,
                "audio_path": m.audio_path,
                "labels": {
                    "role": m.role,
                    "bpm": m.bpm,
                    "key": m.key,
                },
                "score": resp_hit.get("fused_score") if resp_hit else None,
            }

        trials.append({
            "query_id": qid,
            "category": category,
            "description": description,
            "prompt": prompt,
            "constraints": {
                k: v for k, v in raw_query.items() if k not in ("text", "top_k", "language")
            },
            "candidates": candidates,
        })

    result_payload = {
        "version": "1.0.0",
        "name": "musa-listening-trials-v1",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "description": "Pre-computed candidate loops for Configs A, B, and D across the 25 curated listening queries",
        "trials": trials,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp_path = args.output.with_suffix(".tmp")
    temp_path.write_text(json.dumps(result_payload, indent=2) + "\n")
    temp_path.replace(args.output)
    print(f"Successfully wrote {len(trials)} trials to {args.output}")


if __name__ == "__main__":
    main()
