"""Portable RM-006 corpus ledger and scoring eligibility audit."""

from collections import Counter, defaultdict
from pathlib import Path

from musa.generated.instrument import Attempt, Ledger
from musa.generated.instrument_effect import EffectRequest
from musa.retrieval.contracts.artifacts import file_hash

PENDING = {"scheduled", "running"}


class EffectAttempt(Attempt):
    request: EffectRequest


class EffectLedger(Ledger):
    attempts: list[EffectAttempt]

    @staticmethod
    def request_key(request):
        return request.instrument_id, request.effect_id, request.seed


def read_ledger(path: Path, digest, plan):
    data = path.read_bytes()
    ledger = EffectLedger.model_validate_json(data)
    ledger.check_plan(digest, plan)
    return ledger


def audit(ledger, ledger_path, hash_failures):
    coverage = defaultdict(Counter)
    by_wav = defaultdict(list)
    by_pcm = defaultdict(list)
    for row in ledger.attempts:
        request = row.request
        coverage[request.split, request.instrument_id, request.effect_id][row.state] += 1
        if row.clip:
            by_wav[row.clip.file.sha256].append(row)
            by_pcm[row.clip.pcm_sha256].append(row)

    hash_failures = sorted(hash_failures)
    usable_ids = {row.request.attempt_id for row in ledger.attempts if row.clip}
    if len(set(hash_failures)) != len(hash_failures) or not set(hash_failures) <= usable_ids:
        raise ValueError("invalid set of audio hash failures")
    pending = [row.request.attempt_id for row in ledger.attempts if row.state in PENDING]
    zero_held_out = [
        [instrument, effect] for (split, instrument, effect), counts in sorted(coverage.items())
        if split == "held-out" and not counts["usable"]
    ]
    collisions = []
    for kind, groups in (("wav", by_wav), ("pcm", by_pcm)):
        for digest, rows in sorted(groups.items()):
            if len(rows) < 2:
                continue
            collisions.append({
                "type": kind, "sha256": digest,
                "attempt_ids": sorted(row.request.attempt_id for row in rows),
                "cross_split": len({row.request.split for row in rows}) > 1,
                "conflicting_labels": len({(row.request.instrument_id, row.request.effect_id)
                                           for row in rows}) > 1,
            })
    blocked = {
        "pending_attempts": pending,
        "hash_failures": hash_failures,
        "zero_held_out_positives": zero_held_out,
        "cross_split_duplicates": [group for group in collisions if group["cross_split"]],
        "conflicting_labels": [group for group in collisions if group["conflicting_labels"]],
    }
    return {
        "protocol_sha256": ledger.protocol_sha256,
        "ledger_sha256": file_hash(ledger_path),
        "configuration_sha256": ledger.configuration_sha256,
        "attempts": len(ledger.attempts),
        "terminal_attempts": len(ledger.attempts) - len(pending),
        "verified_usable_clips": len(usable_ids) - len(hash_failures),
        "coverage": [
            {"split": split, "instrument_id": instrument, "effect_id": effect,
             "scheduled": sum(counts.values()), "usable": counts["usable"], "states": dict(counts)}
            for (split, instrument, effect), counts in sorted(coverage.items())
        ],
        "collisions": collisions, "gate_findings": blocked,
        "eligible_for_scoring": not any(blocked.values()),
    }
