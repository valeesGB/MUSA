"""Replay RM-007 rankings against frozen recipe-defined relevance."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import isfinite
from statistics import mean

from musa.generated.controlled_synthetic import matches_query

MODELS = ("clap", "mulan", "clamp3")
METHODS = (*MODELS, "random", "metadata")
CUTOFFS = (1, 5, 10)
SUMMARY_METRICS = (
    "hit_at_1",
    "hit_at_5",
    "hit_at_10",
    "recall_at_1",
    "recall_at_5",
    "recall_at_10",
    "precision_at_1",
    "precision_at_5",
    "precision_at_10",
    "full_ap",
    "effect_only_ap",
)


def ranked(ids, scores):
    if len(scores) != len(ids) or not all(type(score) in (float, int) and isfinite(score) for score in scores):
        raise ValueError("invalid score vector")
    order = sorted(range(len(ids)), key=lambda index: (-scores[index], ids[index]))
    return {"order": order, "scores": scores}


def reference_scores(method, ids, requests, query, seed):
    if method == "metadata":
        return [int(matches_query(query, request)) for request in requests]
    if method != "random":
        raise ValueError(f"unknown reference method: {method}")
    order = sorted(
        range(len(ids)),
        key=lambda index: (
            sha256(f"{seed}:{query.query_id}:{ids[index]}".encode()).hexdigest(),
            ids[index],
        ),
    )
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
    return {
        "wins": wins,
        "ties": ties,
        "losses": losses,
        "complete": complete,
        "missing": missing,
        "win_credit": (wins + ties / 2) / complete if complete else None,
    }


def outcome(target, competitor):
    if target is None or competitor is None:
        return "missing"
    if target == competitor:
        return "ties"
    return "wins" if target > competitor else "losses"


def same_seed(query, requests, scores, effects, seeds):
    """Compare target effect vs competing effects on the exact same (profile_id, seed) dry stem."""
    by_condition = {
        (request.effect_id, request.seed): score
        for request, score in zip(requests, scores, strict=True)
        if request.profile_id == query.profile_id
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


def _means(rows, metrics):
    return {name: mean(row[name] for row in rows) for name in metrics}


def _grouped(queries, per_query):
    by_effect = {}
    for effect in sorted({q.effect_id for q in queries}):
        rows = [per_query[q.query_id] for q in queries if q.effect_id == effect]
        by_effect[effect] = _means(rows, SUMMARY_METRICS)

    by_instrument = {}
    for instrument in sorted({q.required_attributes.instrument_id for q in queries}):
        rows = [per_query[q.query_id] for q in queries if q.required_attributes.instrument_id == instrument]
        by_instrument[instrument] = _means(rows, SUMMARY_METRICS)

    by_form = {}
    for form in sorted({q.required_attributes.form for q in queries}):
        rows = [per_query[q.query_id] for q in queries if q.required_attributes.form == form]
        by_form[form] = _means(rows, SUMMARY_METRICS)

    by_instrument_form = {}
    for key in sorted({(q.required_attributes.instrument_id, q.required_attributes.form) for q in queries}):
        rows = [
            per_query[q.query_id]
            for q in queries
            if (q.required_attributes.instrument_id, q.required_attributes.form) == key
        ]
        by_instrument_form[f"{key[0]}:{key[1]}"] = _means(rows, SUMMARY_METRICS)

    overall = _means([per_query[q.query_id] for q in queries], SUMMARY_METRICS)
    return {
        "overall": overall,
        "by_effect": by_effect,
        "by_instrument": by_instrument,
        "by_form": by_form,
        "by_instrument_form": by_instrument_form,
    }


def measure(rankings, queries, requests, effects, seeds, cutoffs=CUTOFFS, *, expected_effect_pool=10):
    """Score full held-out rankings and matched-profile effect-only rankings."""
    per_query = {}
    directed = {
        target: {rival: Counter() for rival in effects if rival != target}
        for target in effects
    }
    group_by_effect = {effect: Counter() for effect in effects}
    cutoff_totals = {k: {"queries_with_hit": 0, "correct_results": 0, "total_slots": 0, "total_positives": 0} for k in cutoffs}

    for query in queries:
        row = rankings[query.query_id]
        ordered = [requests[index] for index in row["order"]]
        full_rel = [matches_query(query, req) for req in ordered]
        total_pos = sum(full_rel)
        if total_pos <= 0:
            raise ValueError(f"query {query.query_id} has zero positives in catalog")

        effect_pool = [matches_query(query, req) for req in ordered if req.profile_id == query.profile_id]
        if expected_effect_pool is not None and len(effect_pool) != expected_effect_pool:
            raise ValueError(
                f"query {query.query_id} effect-only pool size {len(effect_pool)} != {expected_effect_pool}"
            )

        q_metrics = {
            "total_positives": total_pos,
            "effect_only_pool_size": len(effect_pool),
            "full_ap": average_precision(full_rel),
            "effect_only_ap": average_precision(effect_pool),
        }
        for k in cutoffs:
            if len(full_rel) < k:
                raise ValueError(f"catalog size {len(full_rel)} smaller than cutoff k={k}")
            hits_k = sum(full_rel[:k])
            hit_flag = 1.0 if hits_k >= 1 else 0.0
            q_metrics[f"hit_at_{k}"] = hit_flag
            q_metrics[f"recall_at_{k}"] = hits_k / total_pos
            q_metrics[f"precision_at_{k}"] = hits_k / k
            q_metrics[f"correct_at_{k}"] = hits_k
            cutoff_totals[k]["queries_with_hit"] += int(hits_k >= 1)
            cutoff_totals[k]["correct_results"] += hits_k
            cutoff_totals[k]["total_slots"] += k
            cutoff_totals[k]["total_positives"] += total_pos

        per_query[query.query_id] = q_metrics

        pairs, groups = same_seed(query, requests, row["scores"], effects, seeds)
        for rival, counts in pairs.items():
            directed[query.effect_id][rival].update(counts)
        group_by_effect[query.effect_id].update(groups)

    overall_groups = sum(group_by_effect.values(), Counter())
    cutoff_summary = {
        str(k): {
            **stats,
            "queries": len(queries),
            "hit_rate": stats["queries_with_hit"] / len(queries),
            "precision": stats["correct_results"] / stats["total_slots"],
            "recall": stats["correct_results"] / stats["total_positives"],
        }
        for k, stats in cutoff_totals.items()
    }
    return {
        **_grouped(queries, per_query),
        "cutoffs": cutoff_summary,
        "per_query": per_query,
        "same_seed": {
            "directed_pairs": {
                target: {rival: credit_summary(counts) for rival, counts in rivals.items()}
                for target, rivals in directed.items()
            },
            "complete_groups": {
                "overall": credit_summary(overall_groups),
                "by_effect": {effect: credit_summary(counts) for effect, counts in group_by_effect.items()},
            },
        },
    }


def paired_differences(results, queries):
    """Compute paired model differences (A - B) on identical query_ids."""
    output = {}
    for left, right in combinations(MODELS, 2):
        deltas = {
            query.query_id: {
                metric: (
                    results[left]["per_query"][query.query_id][metric]
                    - results[right]["per_query"][query.query_id][metric]
                )
                for metric in SUMMARY_METRICS
            }
            for query in queries
        }
        output[f"{left}_minus_{right}"] = _grouped(queries, deltas)
    return output
