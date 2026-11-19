"""Replay RM-006 rankings against frozen prompt-derived relevance."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import isfinite
from statistics import mean

MODELS = ("clap", "mulan", "clamp3")
METHODS = (*MODELS, "random", "metadata")
JOINT_METRICS = ("within_instrument_ap", "full_ap", "precision_at_5")
CONTROL_METRICS = ("full_ap", "precision_at_5")


def matches(query, request):
    return (request.instrument_id == query.instrument_id
            and (query.effect_id is None or request.effect_id == query.effect_id))


def ranked(ids, scores):
    if len(scores) != len(ids) or not all(type(score) in (float, int) and isfinite(score) for score in scores):
        raise ValueError("invalid score vector")
    order = sorted(range(len(ids)), key=lambda index: (-scores[index], ids[index]))
    return {"order": order, "scores": scores}


def reference_scores(method, ids, requests, query, seed):
    if method == "metadata":
        return [int(matches(query, request)) for request in requests]
    order = sorted(range(len(ids)), key=lambda index: (
        sha256(f"{seed}:{query.query_id}:{ids[index]}".encode()).hexdigest(), ids[index],
    ))
    scores = [0] * len(ids)
    for rank, index in enumerate(order):
        scores[index] = -rank
    return scores


def average_precision(relevance):
    hits = 0
    precision_sum = 0.0
    for rank, relevant in enumerate(relevance, start=1):
        if relevant:
            hits += 1
            precision_sum += hits / rank
    if not hits:
        raise ValueError("no relevant clips for average precision")
    return precision_sum / hits


def credit_summary(counts):
    wins, ties, losses, missing = (counts[key] for key in ("wins", "ties", "losses", "missing"))
    complete = wins + ties + losses
    return {"wins": wins, "ties": ties, "losses": losses, "complete": complete, "missing": missing,
            "win_credit": (wins + ties / 2) / complete if complete else None}


def outcome(target, competitor):
    if target is None or competitor is None:
        return "missing"
    if target == competitor:
        return "ties"
    return "wins" if target > competitor else "losses"


def same_seed(query, requests, scores, effects, seeds):
    by_condition = {
        (request.effect_id, request.seed): score for request, score in zip(requests, scores, strict=True)
        if request.instrument_id == query.instrument_id
    }
    other_effects = [effect for effect in effects if effect != query.effect_id]
    pairs = {effect: Counter() for effect in other_effects}
    groups = Counter()
    for seed in seeds:
        target = by_condition.get((query.effect_id, seed))
        rivals = {effect: by_condition.get((effect, seed)) for effect in other_effects}
        for effect, score in rivals.items():
            pairs[effect][outcome(target, score)] += 1
        best_rival = max(rivals.values()) if all(score is not None for score in rivals.values()) else None
        groups[outcome(target, best_rival)] += 1
    return pairs, groups


def means(rows, metrics):
    return {name: mean(row[name] for row in rows) for name in metrics}


def grouped(queries, per_query):
    crossed = [q for q in queries if q.effect_id is not None]
    labels = {
        (q.instrument_id, q.effect_id): [] for q in crossed
    }
    for query in crossed:
        labels[query.instrument_id, query.effect_id].append(per_query[query.query_id])
    label_means = {key: means(rows, JOINT_METRICS) for key, rows in labels.items()}
    by_dimension = {}
    for dimension, offset in (("by_instrument", 0), ("by_effect", 1)):
        by_dimension[dimension] = {
            key: means([row for label, row in label_means.items() if label[offset] == key], JOINT_METRICS)
            for key in sorted({label[offset] for label in labels})
        }
    controls = {q.instrument_id: per_query[q.query_id] for q in queries if q.effect_id is None}
    return {
        "macro": means(list(label_means.values()), JOINT_METRICS),
        "by_label": {f"{instrument}/{effect}": row for (instrument, effect), row in label_means.items()},
        **by_dimension,
        "control_macro": means(list(controls.values()), CONTROL_METRICS),
        "controls_by_instrument": controls,
    }


def measure(rankings, queries, requests, effects, seeds, k):
    per_query = {}
    pair_totals = {effect: {other: Counter() for other in effects if other != effect} for effect in effects}
    group_totals = {effect: Counter() for effect in effects}
    confusions = {effect: Counter() for effect in effects}
    phrasing = {}
    for query in queries:
        row = rankings[query.query_id]
        ordered_requests = [requests[index] for index in row["order"]]
        relevant = [matches(query, request) for request in ordered_requests]
        result = {
            "full_ap": average_precision(relevant),
            "precision_at_5": sum(relevant[:k]) / k,
            "full_positives": sum(relevant),
        }
        if query.effect_id is not None:
            instrument = [request for request in ordered_requests if request.instrument_id == query.instrument_id]
            within = [request.effect_id == query.effect_id for request in instrument]
            result["within_instrument_ap"] = average_precision(within)
            result["within_instrument_candidates"] = len(instrument)
            pairs, groups = same_seed(query, requests, row["scores"], effects, seeds)
            top_effects = Counter(request.effect_id for request in instrument[:k])
            result["same_seed_pairs"] = {effect: credit_summary(counts) for effect, counts in pairs.items()}
            result["same_seed_complete_groups"] = credit_summary(groups)
            result["within_instrument_top_5_effects"] = dict(top_effects)
            confusions[query.effect_id].update(top_effects)
            for effect, counts in pairs.items():
                pair_totals[query.effect_id][effect].update(counts)
            group_totals[query.effect_id].update(groups)
            phrasing.setdefault(f"{query.instrument_id}/{query.effect_id}", []).append(result)
        per_query[query.query_id] = result
    spreads = {}
    for label, rows in phrasing.items():
        spreads[label] = {}
        for metric in JOINT_METRICS:
            values = [row[metric] for row in rows]
            low, high = min(values), max(values)
            spreads[label][metric] = {"min": low, "max": high, "spread": high - low}
    return {
        **grouped(queries, per_query), "by_query": per_query, "phrasing_spread": spreads,
        "same_seed_pairs": {effect: {other: credit_summary(counts) for other, counts in pairs.items()}
                            for effect, pairs in pair_totals.items()},
        "same_seed_complete_groups": {effect: credit_summary(counts) for effect, counts in group_totals.items()},
        "within_instrument_top_5_effects": {
            effect: {other: counts[other] for other in effects} for effect, counts in confusions.items()
        },
    }


def paired_differences(results, queries):
    paired = {}
    for first, second in combinations(MODELS, 2):
        per_query = {}
        for query in queries:
            a = results[first]["by_query"][query.query_id]
            b = results[second]["by_query"][query.query_id]
            names = CONTROL_METRICS if query.effect_id is None else JOINT_METRICS
            per_query[query.query_id] = {metric: a[metric] - b[metric] for metric in names}
        paired[f"{first}_minus_{second}"] = {**grouped(queries, per_query), "by_query": per_query}
    return paired
