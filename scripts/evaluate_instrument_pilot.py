"""Rank the RM-005 held-out audio and replay metrics from saved full rankings."""

import argparse
import hashlib
import io
import json
from pathlib import Path
from statistics import mean
import time

import numpy as np
import soundfile as sf

from musa.generated.instrument import PILOT, PROTOCOLS, AudioInput, Ranking, load_ledger, load_protocol
from musa.generated.runner import durable
from musa.retrieval.clap import ClapEncoder, prepare_waveform
from musa.retrieval.contracts.artifacts import file_hash
from scripts.assess_instrument_pilot import report as assessment_report
from scripts.generate_instrument_pilot import REPO, verify_audio

METHODS = ("clap", "metadata", "random")


def inputs(root, *, verify_files=True, protocol=PILOT):
    digest, settings, _, queries = load_protocol(REPO, protocol)
    ledger = load_ledger(root, REPO, protocol)
    assessment = root / "assessment.json"
    expected_assessment = assessment_report(root, verify_files=verify_files, protocol=protocol)
    if json.loads(assessment.read_bytes()) != expected_assessment:
        raise ValueError("assessment sidecar disagrees with the verified ledger")
    if ledger.check_splits():
        raise ValueError("cross-split duplicate PCM; evaluation quarantined")
    rows = sorted((row for row in ledger.attempts if row.clip and row.request.split == "held-out"),
                  key=lambda row: row.clip.candidate_id)
    clips = {row.clip.candidate_id: row.clip for row in rows}
    truth = {row.clip.candidate_id: row.request.instrument_id for row in rows}
    receipt = {"version": 1, "protocol_sha256": digest,
               "ledger_sha256": file_hash(root / "ledger.json"),
               "assessment_sha256": file_hash(assessment)}
    return receipt, settings["retrieval"], queries, clips, truth


def encode(encoder, data):
    pcm, rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    return encoder.audio(prepare_waveform(pcm, rate))[0]


def score_order(ids, scores):
    return sorted(zip(ids, scores, strict=True), key=lambda pair: (-pair[1], pair[0]))


def baseline(method, query, clips, truth, seed):
    if method == "metadata":
        return sorted(clips, key=lambda cid: (truth[cid] != query.instrument_id, cid))
    return sorted(clips, key=lambda cid: (
        hashlib.sha256(f"{seed}:{query.query_id}:{cid}".encode()).hexdigest(), cid))


def build(root, checkpoint, device, options, queries, clips, truth, deadline):
    if file_hash(checkpoint) != options["checkpoint_sha256"]:
        raise ValueError("retrieval checkpoint disagrees with protocol")
    encoder = ClapEncoder(checkpoint, device=device)
    vectors = []
    for clip in clips.values():
        if time.monotonic() >= deadline:
            raise TimeoutError("retrieval time budget exhausted")
        vectors.append(encode(encoder, verify_audio(root, clip)))
    text = encoder.text([query.text for query in queries])
    cosine = np.asarray(vectors) @ text.T if vectors else np.empty((0, len(queries)))
    rows = []
    for index, query in enumerate(queries):
        semantic = dict(zip(clips, cosine[:, index].tolist(), strict=True))
        for method in METHODS:
            if method == "clap":
                ordered = score_order(semantic, semantic.values())
                order = [cid for cid, _ in ordered]
                scores = [score for _, score in ordered]
            else:
                order = baseline(method, query, clips, truth, options["random_seed"])
                scores = [float(truth[cid] == query.instrument_id) for cid in order] if method == "metadata" else [0.0] * len(order)
            candidates = [AudioInput(candidate_id=cid, audio_sha256=clips[cid].file.sha256) for cid in order]
            rows.append(Ranking(query_id=query.query_id, method=method, candidates=candidates, scores=scores))
    return rows, encoder.tokenizer_fingerprint


def summary(rows):
    result = {}
    for name in ("precision", "recall"):
        values = [row[name] for row in rows if row[name] is not None]
        result[name] = mean(values) if values else None
        result[f"{name}_defined"] = len(values)
    return result


def metrics(rankings, options, queries, clips, truth):
    by_key = {(row.query_id, row.method): row for row in rankings}
    expected = {(query.query_id, method) for query in queries for method in METHODS}
    if by_key.keys() != expected or len(rankings) != len(expected):
        raise ValueError("incomplete or duplicate ranking coverage")
    k = options["k"]
    individual = []
    for query in queries:
        relevant = sum(label == query.instrument_id for label in truth.values())
        for method in METHODS:
            row = by_key[query.query_id, method]
            ids = [item.candidate_id for item in row.candidates]
            if set(ids) != clips.keys() or any(item.audio_sha256 != clips[item.candidate_id].file.sha256
                                               for item in row.candidates):
                raise ValueError("ranking candidate/hash join mismatch")
            if method == "clap":
                order = score_order(ids, row.scores)
                if ids != [cid for cid, _ in order]:
                    raise ValueError("CLAP ranking disagrees with stored score order")
            elif ids != baseline(method, query, clips, truth, options["random_seed"]):
                raise ValueError("baseline order disagrees with protocol")
            top = ids[:k]
            hits = sum(truth[cid] == query.instrument_id for cid in top)
            individual.append({"query_id": query.query_id, "instrument_id": query.instrument_id,
                               "method": method, "returned": len(top), "relevant": relevant,
                               "matches": hits, "precision": hits / k,
                               "recall": hits / relevant if relevant else None,
                               "known_matches": 0, "known_nonmatches": 0, "unknown": len(top),
                               "judged_coverage": 0 if top else None,
                               "precision_bounds": [0, len(top) / k]})
    aggregates = {}
    for method in METHODS:
        classes = {
            target: summary([row for row in individual if row["method"] == method and row["instrument_id"] == target])
            for target in sorted({query.instrument_id for query in queries})
        }
        aggregates[method] = {"by_instrument": classes, "macro": summary(classes.values())}
    return {"k": k, "held_out_clips": len(clips), "queries": individual, "aggregates": aggregates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--checkpoint", type=Path, help="Encode and rank. Omit to replay saved evidence.")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--metadata-only", action="store_true",
                        help="Replay published evidence without local WAV files.")
    parser.add_argument("--protocol", choices=PROTOCOLS, default=PILOT)
    args = parser.parse_args()
    if args.checkpoint and args.metadata_only:
        parser.error("--metadata-only is available only for replay")
    deadline = time.monotonic() + load_protocol(REPO, args.protocol)[1]["limits"]["retrieval_wall_seconds"]
    receipt, options, queries, clips, truth = inputs(
        args.root, verify_files=not args.metadata_only, protocol=args.protocol)
    path = args.root / "rankings.json"
    report_path = args.root / "retrieval.json"
    if args.checkpoint:
        rankings, tokenizer = build(args.root, args.checkpoint, args.device, options, queries,
                                    clips, truth, deadline)
        evidence = {"receipt": receipt, "device": args.device, "tokenizer_sha256": tokenizer,
                    "rankings": [row.model_dump() for row in rankings]}
    else:
        evidence = json.loads(path.read_bytes())
        if evidence["receipt"] != receipt:
            raise ValueError("rankings bind a different protocol, ledger or assessment")
        rankings = [Ranking(**row) for row in evidence["rankings"]]
    report = metrics(rankings, options, queries, clips, truth)
    if args.checkpoint:
        if time.monotonic() >= deadline:
            raise TimeoutError("retrieval time budget exhausted")
        durable(path, (json.dumps(evidence, sort_keys=True) + "\n").encode())
    report = {"receipt": receipt, "rankings_sha256": file_hash(path), **report}
    if args.checkpoint:
        durable(report_path, (json.dumps(report, indent=2, sort_keys=True) + "\n").encode())
    elif json.loads(report_path.read_bytes()) != report:
        raise ValueError("saved metrics disagree with replay")
    print(json.dumps(report["aggregates"], indent=2))


if __name__ == "__main__":
    main()
