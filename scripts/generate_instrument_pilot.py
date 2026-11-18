"""Generate or verify a local RM-005 attempt ledger."""

import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import time

import numpy as np
import soundfile as sf

from musa.generated.instrument import Attempt, Clip, Ledger, candidate_id, load_ledger, load_protocol
from musa.generated.models import Generator
from musa.generated.runner import durable, object_file, writer
from musa.generated.stable_audio import StableAudio, prepare

REPO = Path(__file__).resolve().parents[1]


def pcm_digest(pcm, rate):
    digest = hashlib.sha256(f"{rate}:{pcm.shape[0]}:{pcm.shape[1]}:".encode())
    digest.update(pcm.astype("<f4", copy=False).tobytes())
    return digest.hexdigest()


def verify_audio(root, clip):
    data = clip.file.verify(root).read_bytes()
    if hashlib.sha256(data).hexdigest() != clip.file.sha256:
        raise ValueError("audio changed during verification")
    info = sf.info(io.BytesIO(data))
    pcm, rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
    if (info.format != "WAV" or info.subtype != "FLOAT" or rate != clip.sample_rate
            or pcm.shape != (clip.frames, clip.channels) or not np.isfinite(pcm).all()
            or pcm_digest(pcm, rate) != clip.pcm_sha256):
        raise ValueError(f"invalid audio receipt for {clip.candidate_id}")
    return data


def verify(root, ledger):
    provenance = Generator.model_validate_json((root / "generator.json").read_bytes())
    provenance.environment.verify(root)
    if provenance.configuration_sha256 != ledger.configuration_sha256:
        raise ValueError("ledger and generator provenance disagree")
    coverage = {}
    for row in ledger.attempts:
        if row.clip:
            verify_audio(root, row.clip)
        key = f"{row.request.split}/{row.request.instrument_id}"
        coverage.setdefault(key, Counter())[row.state] += 1
    return {"coverage": coverage, "split_conflicts": ledger.check_splits()}


def run(root, snapshot):
    digest, settings, plan, _ = load_protocol(REPO)
    limits = settings["limits"]
    with writer(root):
        ledger_path = root / "ledger.json"
        provenance_path = root / "generator.json"
        if ledger_path.exists():
            ledger = load_ledger(root, REPO)
            audit = verify(root, ledger)
            if all(row.state not in ("scheduled", "running") for row in ledger.attempts):
                return audit
            generator = prepare(root, snapshot)
            if provenance_path.read_text() != generator.model_dump_json():
                raise ValueError("generator configuration or environment changed")
            if ledger.configuration_sha256 != generator.configuration_sha256:
                raise ValueError("ledger generator configuration changed")
        else:
            generator = prepare(root, snapshot)
            ledger = Ledger(protocol_sha256=digest, configuration_sha256=generator.configuration_sha256,
                            attempts=[Attempt(request=request) for request in plan])
            durable(provenance_path, generator.model_dump_json().encode())

        start = time.monotonic()
        rows = list(ledger.attempts)
        backend = StableAudio(snapshot, root)

        def publish():
            current = Ledger(protocol_sha256=digest,
                             configuration_sha256=generator.configuration_sha256,
                             elapsed_seconds=ledger.elapsed_seconds + time.monotonic() - start,
                             attempts=rows)
            durable(ledger_path, current.model_dump_json(indent=2).encode())

        for index, row in enumerate(rows):
            if row.state == "running":
                rows[index] = Attempt(request=row.request, state="interrupted_uncertain",
                                      reason="Previous writer stopped during inference")
        publish()

        for index, row in enumerate(rows):
            if row.state != "scheduled":
                continue
            request = row.request
            remaining_seconds = limits["generation_wall_seconds"] - ledger.elapsed_seconds - (time.monotonic() - start)
            current_bytes = sum(path.stat().st_size for path in root.rglob("*") if path.is_file())
            # Reserve space for the returned waveform and ledger before invoking the generator.
            if remaining_seconds <= 0 or current_bytes + 32 * 1024**2 > limits["storage_gib"] * 1024**3:
                rows[index] = Attempt(request=request, state="resource_exhausted",
                                      reason="Generation wall-time or storage budget exhausted")
                publish()
                continue
            rows[index] = Attempt(request=request, state="running")
            publish()
            try:
                pcm, rate = backend(request)
            except Exception as exc:
                rows[index] = Attempt(request=request, state="generation_failed",
                                      reason=f"{type(exc).__name__}: {exc}")
                publish()
                continue
            try:
                if (type(rate) is not int or rate <= 0 or pcm.dtype != np.float32
                        or pcm.ndim != 2 or not pcm.size or not np.isfinite(pcm).all()):
                    raise ValueError("invalid PCM payload")
                stream = io.BytesIO()
                sf.write(stream, pcm, rate, format="WAV", subtype="FLOAT")
                data = stream.getvalue()
                decoded, decoded_rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
                if decoded_rate != rate or not np.array_equal(decoded, pcm):
                    raise ValueError("FLOAT WAV round trip changed PCM")
            except Exception as exc:
                rows[index] = Attempt(request=request, state="decode_failed",
                                      reason=f"{type(exc).__name__}: {exc}")
            else:
                ref = object_file(root, data, ".wav")
                clip = Clip(candidate_id=candidate_id(request, ref.sha256), file=ref,
                            pcm_sha256=pcm_digest(pcm, rate), frames=pcm.shape[0],
                            channels=pcm.shape[1], sample_rate=rate)
                rows[index] = Attempt(request=request, state="usable", clip=clip)
            publish()
        return verify(root, load_ledger(root, REPO))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--snapshot", type=Path, help="Generate with this pinned snapshot. Omit to verify.")
    args = parser.parse_args()
    result = run(args.root, args.snapshot) if args.snapshot else verify(args.root, load_ledger(args.root, REPO))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
