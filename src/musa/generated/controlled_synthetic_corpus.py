"""Portable RM-007 corpus ledger, provenance, and scoring eligibility audit."""

from collections import Counter, defaultdict
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform

from musa.generated.controlled_synthetic import (
    CHANNELS,
    DSP_VERSION,
    PROTOCOL,
    SAMPLE_RATE,
    WAV_SUBTYPE,
    SynthRequest,
)
from musa.generated.instrument import Attempt, Digest, Ledger, Record
from musa.retrieval.contracts.artifacts import file_hash

PENDING = {"scheduled", "running"}


class SynthAttempt(Attempt):
    request: SynthRequest


class SynthLedger(Ledger):
    attempts: list[SynthAttempt]

    @staticmethod
    def request_key(request):
        return request.profile_id, request.effect_id, request.seed


class RendererConfiguration(Record):
    protocol: str
    dsp_version: str
    sample_rate: int
    channels: int
    wav_subtype: str
    python: str
    platform: str
    packages: dict[str, str]
    renderer_settings: dict[str, object]
    effect_params: dict[str, object]
    configuration_sha256: Digest


def build_renderer_configuration(settings: dict[str, object]) -> RendererConfiguration:
    renderer = settings["renderer"]
    packages = {name: importlib.metadata.version(name) for name in renderer["packages"]}
    for name, expected in renderer["packages"].items():
        if packages[name] != expected:
            raise ValueError(f"renderer pin mismatch for {name}: installed {packages[name]} != frozen {expected}")
    payload = {
        "protocol": PROTOCOL,
        "dsp_version": DSP_VERSION,
        "sample_rate": SAMPLE_RATE,
        "channels": CHANNELS,
        "wav_subtype": WAV_SUBTYPE,
        "renderer_settings": renderer,
        "effect_params": settings["effect_params"],
    }
    config_sha = hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()
    return RendererConfiguration(
        protocol=PROTOCOL,
        dsp_version=DSP_VERSION,
        sample_rate=SAMPLE_RATE,
        channels=CHANNELS,
        wav_subtype=WAV_SUBTYPE,
        python=platform.python_version(),
        platform=platform.platform(),
        packages=packages,
        renderer_settings=renderer,
        effect_params=settings["effect_params"],
        configuration_sha256=config_sha,
    )


def read_ledger(path: Path, digest: str, plan: list[SynthRequest]) -> SynthLedger:
    data = path.read_bytes()
    ledger = SynthLedger.model_validate_json(data)
    ledger.check_plan(digest, plan)
    return ledger


def audit(
    ledger: SynthLedger,
    ledger_path: Path,
    hash_failures: list[str],
    *,
    dev_rerender_verified: bool = False,
    effect_fixtures_verified: bool = False,
) -> dict[str, object]:
    coverage: dict[tuple[str, str, str, str], Counter] = defaultdict(Counter)
    by_condition_held_out: dict[str, int] = defaultdict(int)
    by_stem_frames: dict[tuple[str, int], set[int]] = defaultdict(set)
    by_wav: dict[str, list[SynthAttempt]] = defaultdict(list)
    by_pcm: dict[str, list[SynthAttempt]] = defaultdict(list)
    frame_mismatches: list[str] = []

    all_conditions = sorted({row.request.condition_id for row in ledger.attempts})
    for row in ledger.attempts:
        req = row.request
        coverage[req.split, req.instrument_id, req.form, req.effect_id][row.state] += 1
        if row.clip:
            by_wav[row.clip.file.sha256].append(row)
            by_pcm[row.clip.pcm_sha256].append(row)
            by_stem_frames[req.profile_id, req.seed].add(row.clip.frames)
            if (
                row.clip.frames != req.expected_frames
                or row.clip.channels != CHANNELS
                or row.clip.sample_rate != SAMPLE_RATE
            ):
                frame_mismatches.append(req.attempt_id)
            if req.split == "held-out":
                by_condition_held_out[req.condition_id] += 1

    for (profile_id, seed), frame_set in sorted(by_stem_frames.items()):
        if len(frame_set) > 1:
            frame_mismatches.append(f"stem:{profile_id}:{seed}")

    hash_failures = sorted(hash_failures)
    usable_ids = {row.request.attempt_id for row in ledger.attempts if row.clip}
    if len(set(hash_failures)) != len(hash_failures) or not set(hash_failures) <= usable_ids:
        raise ValueError("invalid set of audio hash failures")

    pending = [row.request.attempt_id for row in ledger.attempts if row.state in PENDING]
    failed = [row.request.attempt_id for row in ledger.attempts if row.state not in PENDING and row.state != "usable"]
    incomplete_held_out = [
        cid for cid in all_conditions if by_condition_held_out.get(cid, 0) != 2
    ]

    collisions = []
    for kind, groups in (("wav", by_wav), ("pcm", by_pcm)):
        for digest, rows in sorted(groups.items()):
            if len(rows) < 2:
                continue
            collisions.append({
                "type": kind,
                "sha256": digest,
                "attempt_ids": sorted(row.request.attempt_id for row in rows),
                "cross_split": len({row.request.split for row in rows}) > 1,
                "conflicting_labels": len({row.request.condition_id for row in rows}) > 1,
            })

    blocked = {
        "pending_attempts": pending,
        "failed_attempts": failed,
        "hash_failures": hash_failures,
        "frame_count_mismatches": sorted(set(frame_mismatches)),
        "incomplete_held_out_conditions": incomplete_held_out,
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
        "dev_rerender_verified": dev_rerender_verified,
        "effect_fixtures_verified": effect_fixtures_verified,
        "coverage": [
            {
                "split": split,
                "instrument_id": instrument,
                "form": form,
                "effect_id": effect,
                "scheduled": sum(counts.values()),
                "usable": counts["usable"],
                "states": dict(counts),
            }
            for (split, instrument, form, effect), counts in sorted(coverage.items())
        ],
        "collisions": collisions,
        "gate_findings": blocked,
        "eligible_for_scoring": not any(blocked.values()),
    }
