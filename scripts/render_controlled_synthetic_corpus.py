"""Render, verify, audit, and publish portable corpus evidence for RM-007.

WAV files stay in the local bundle (outside Git).
"""

import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from musa.generated.controlled_synthetic import (
    CHANNELS,
    EFFECT_PHRASES,
    SAMPLE_RATE,
    load_protocol,
)
from musa.generated.controlled_synthetic_corpus import (
    RendererConfiguration,
    SynthAttempt,
    SynthLedger,
    audit,
    build_renderer_configuration,
    read_ledger,
)
from musa.generated.controlled_synthetic_dsp import (
    encode_wav_float,
    render_stem_variants,
)
from musa.generated.instrument import Clip, candidate_id
from musa.generated.runner import durable, object_file, writer
from musa.retrieval.contracts.artifacts import FileReference, file_hash
from scripts.generate_instrument_pilot import REPO, pcm_digest, verify_audio


def _hf_energy_ratio(x: np.ndarray, split_hz: float) -> float:
    spec = np.abs(np.fft.rfft(x.reshape(-1).astype(np.float64))) ** 2
    freqs = np.fft.rfftfreq(len(x), d=1.0 / SAMPLE_RATE)
    total = float(np.sum(spec) + 1e-18)
    return float(np.sum(spec[freqs >= split_hz]) / total)


def verify_effect_fixtures(profiles, settings) -> dict[str, object]:
    """Run acoustic sanity fixtures across percussion, synth bass, and synth pluck before held-out rendering."""
    by_id = {p.profile_id: p for p in profiles}
    probe_ids = ("perc-shot-02", "bass-shot-01", "pluck-shot-01", "perc-loop-02")
    seed = settings["splits"]["development"][0]
    summary = {}
    for pid in probe_ids:
        profile = by_id[pid]
        variants = render_stem_variants(profile, seed, settings)
        dry = variants["dry"].reshape(-1).astype(np.float64)
        frames = {eff: arr.shape[0] for eff, arr in variants.items()}
        if set(frames.values()) != {profile.expected_frames}:
            raise ValueError(f"effect fixture frame mismatch on {pid}: {frames}")

        pcm_hashes = {eff: pcm_digest(arr, SAMPLE_RATE) for eff, arr in variants.items()}
        if len(set(pcm_hashes.values())) != len(EFFECT_PHRASES):
            raise ValueError(f"effect fixture produced duplicate PCM on {pid}")

        # Low-pass must reduce high-frequency energy ratio relative to dry.
        lp = variants["low_pass"].reshape(-1).astype(np.float64)
        cutoff = float(settings["effect_params"]["low_pass"]["cutoff_hz_by_instrument"][profile.instrument_id])
        dry_hf = _hf_energy_ratio(dry, cutoff * 1.5)
        lp_hf = _hf_energy_ratio(lp, cutoff * 1.5)
        if lp_hf >= dry_hf * 0.5:
            raise ValueError(f"low-pass fixture insufficient HF attenuation on {pid}: {lp_hf:.4f} vs {dry_hf:.4f}")

        # Overdrive must meaningfully alter waveform and increase harmonic content or reduce crest factor.
        od = variants["overdrive"].reshape(-1).astype(np.float64)
        dry_crest = float(np.max(np.abs(dry)) / (np.sqrt(np.mean(dry * dry)) + 1e-12))
        od_crest = float(np.max(np.abs(od)) / (np.sqrt(np.mean(od * od)) + 1e-12))
        if od_crest >= dry_crest:
            raise ValueError(f"overdrive fixture did not compress crest factor on {pid}: {od_crest:.3f} vs {dry_crest:.3f}")

        # For one-shots, hall reverb and delay must add substantial tail energy in the second half (1.0s..2.5s).
        tail_stats = {}
        if profile.form == "one_shot":
            tail_start = int(round(SAMPLE_RATE * 1.0))
            dry_tail = float(np.sqrt(np.mean(dry[tail_start:] ** 2)))
            rev_tail = float(np.sqrt(np.mean(variants["hall_reverb"][tail_start:].astype(np.float64) ** 2)))
            del_tail = float(np.sqrt(np.mean(variants["delay"][tail_start:].astype(np.float64) ** 2)))
            if rev_tail <= dry_tail * 2.0 + 1e-4:
                raise ValueError(f"hall_reverb fixture tail too weak on {pid}: {rev_tail:.5f} vs {dry_tail:.5f}")
            if del_tail <= dry_tail * 1.5 + 1e-4:
                raise ValueError(f"delay fixture tail too weak on {pid}: {del_tail:.5f} vs {dry_tail:.5f}")
            tail_stats = {"dry_tail_rms": dry_tail, "reverb_tail_rms": rev_tail, "delay_tail_rms": del_tail}

        summary[pid] = {
            "dry_hf_ratio": dry_hf,
            "low_pass_hf_ratio": lp_hf,
            "dry_crest_factor": dry_crest,
            "overdrive_crest_factor": od_crest,
            **tail_stats,
        }
    return summary


def render_corpus(root: Path, *, write_audit: bool) -> dict[str, object]:
    digest, settings, profiles, _, plan, _ = load_protocol(REPO)
    config = build_renderer_configuration(settings)
    by_profile = {p.profile_id: p for p in profiles}
    dev_seeds = set(settings["splits"]["development"])

    start = time.monotonic()
    # Step 1: Effect-specific fixtures before rendering.
    verify_effect_fixtures(profiles, settings)

    # Step 2: Render all stems dry-first (development first, then held-out).
    stem_order: list[tuple[str, str, int]] = []
    seen_stems: set[tuple[str, int]] = set()
    for req in plan:
        key = (req.profile_id, req.seed)
        if key not in seen_stems:
            seen_stems.add(key)
            stem_order.append((req.split, req.profile_id, req.seed))

    rendered_clips: dict[tuple[str, str, int], tuple[bytes, np.ndarray]] = {}
    with writer(root):
        durable(
            root / "renderer-configuration.json",
            (json.dumps(config.model_dump(), indent=2, sort_keys=True) + "\n").encode("utf-8"),
        )
        for split, profile_id, seed in stem_order:
            profile = by_profile[profile_id]
            variants = render_stem_variants(profile, seed, settings)
            for effect_id, pcm in variants.items():
                wav_bytes = encode_wav_float(pcm, SAMPLE_RATE)
                rendered_clips[profile_id, effect_id, seed] = (wav_bytes, pcm)
            # Development rerender verification before any held-out stem is rendered.
            if split == "development" and seed in dev_seeds:
                rerender = render_stem_variants(profile, seed, settings)
                for effect_id, pcm2 in rerender.items():
                    wav1, pcm1 = rendered_clips[profile_id, effect_id, seed]
                    wav2 = encode_wav_float(pcm2, SAMPLE_RATE)
                    if wav1 != wav2 or pcm_digest(pcm1, SAMPLE_RATE) != pcm_digest(pcm2, SAMPLE_RATE):
                        raise ValueError(f"non-deterministic dev rerender: {profile_id}:{effect_id}:{seed}")

        attempts: list[SynthAttempt] = []
        for req in plan:
            wav_bytes, pcm = rendered_clips[req.profile_id, req.effect_id, req.seed]
            file_ref = object_file(root, wav_bytes, ".wav")
            clip = Clip(
                candidate_id=candidate_id(req, file_ref.sha256),
                file=file_ref,
                pcm_sha256=pcm_digest(pcm, SAMPLE_RATE),
                frames=int(pcm.shape[0]),
                channels=int(pcm.shape[1]),
                sample_rate=SAMPLE_RATE,
            )
            attempts.append(SynthAttempt(request=req, state="usable", clip=clip))

        elapsed = time.monotonic() - start
        if elapsed >= settings["limits"]["render_wall_seconds"]:
            raise TimeoutError("CPU rendering exceeded its frozen wall-clock limit")

        ledger = SynthLedger(
            protocol_sha256=digest,
            configuration_sha256=config.configuration_sha256,
            attempts=attempts,
            elapsed_seconds=elapsed,
        )
        durable(root / "ledger.json", (ledger.model_dump_json(indent=2) + "\n").encode("utf-8"))

    result = audit_bundle(root, dev_rerender_verified=True, effect_fixtures_verified=True)
    if write_audit:
        with writer(root):
            if result["ledger_sha256"] != file_hash(root / "ledger.json"):
                raise ValueError("ledger changed during audit publication")
            durable(root / "audit.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return result


def audit_bundle(
    root: Path, *, dev_rerender_verified: bool = False, effect_fixtures_verified: bool = False
) -> dict[str, object]:
    digest, settings, _, _, plan, _ = load_protocol(REPO)
    config = RendererConfiguration.model_validate_json((root / "renderer-configuration.json").read_bytes())
    expected_config = build_renderer_configuration(settings)
    if config.configuration_sha256 != expected_config.configuration_sha256:
        raise ValueError("renderer configuration disagrees with frozen RM-007 protocol")
    ledger = read_ledger(root / "ledger.json", digest, plan)
    if ledger.configuration_sha256 != config.configuration_sha256:
        raise ValueError("ledger and renderer configuration disagree")

    failures = []
    for row in ledger.attempts:
        if row.clip:
            try:
                verify_audio(root, row.clip)
            except (ValueError, OSError, RuntimeError):
                failures.append(row.request.attempt_id)

    prior_audit = root / "audit.json"
    if not dev_rerender_verified and prior_audit.exists():
        saved = json.loads(prior_audit.read_bytes())
        dev_rerender_verified = bool(saved.get("dev_rerender_verified", False))
        effect_fixtures_verified = bool(saved.get("effect_fixtures_verified", False))
    return audit(
        ledger,
        root / "ledger.json",
        failures,
        dev_rerender_verified=dev_rerender_verified,
        effect_fixtures_verified=effect_fixtures_verified,
    )


def publish_portable(root: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    names = ("ledger.json", "audit.json", "renderer-configuration.json")
    for name in names:
        durable(destination / name, (root / name).read_bytes())
    lines = []
    for name in names:
        rel = (destination / name).resolve().relative_to(REPO.resolve()).as_posix()
        lines.append(f"{file_hash(destination / name)}  {rel}")
    durable(destination / "SHA256SUMS", ("\n".join(lines) + "\n").encode("utf-8"))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Local bundle directory (holds WAVs outside Git)")
    parser.add_argument("--render", action="store_true", help="Render all 375 WAVs after dev/effect checks.")
    parser.add_argument("--write-audit", action="store_true", help="Save audit.json next to ledger.json.")
    parser.add_argument("--publish", type=Path, help="Export portable JSON evidence and SHA256SUMS (no WAVs).")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if args.render:
        result = render_corpus(root, write_audit=args.write_audit)
    else:
        with writer(root):
            result = audit_bundle(root)
        if args.write_audit:
            with writer(root):
                if result["ledger_sha256"] != file_hash(root / "ledger.json"):
                    raise ValueError("ledger changed during audit publication")
                durable(root / "audit.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf-8"))

    if args.publish:
        if not result["eligible_for_scoring"]:
            raise SystemExit("refusing to publish ineligible corpus")
        publish_portable(root, args.publish.resolve())

    print(json.dumps(result, indent=2, sort_keys=True))
    if not result["eligible_for_scoring"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
