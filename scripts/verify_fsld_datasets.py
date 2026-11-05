#!/usr/bin/env python3
"""Verify downloaded FSLD archives, extracted audio, and both local catalogs.

Run after both download scripts, including --extract for the full dataset.
Requires Zenodo record metadata at data/raw/fsld/zenodo_record_3967852.json.
"""

import hashlib
import json
import zipfile
import zlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/fsld"
PROCESSED = ROOT / "data/processed"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> None:
    record = json.loads((RAW / "zenodo_record_3967852.json").read_text())
    report = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "archives": {}}
    for name, path in (
        ("annotations.zip", RAW / "annotations.zip"),
        ("FSL10K.zip", RAW / "full/FSL10K.zip"),
    ):
        source = next(f for f in record["files"] if f["key"] == name)
        require(path.stat().st_size == source["size"], f"Wrong size: {path}")
        algorithm, expected = source["checksum"].split(":", 1)
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, algorithm).hexdigest()
        require(actual == expected, f"Checksum mismatch: {path}")
        report["archives"][name] = {"bytes": path.stat().st_size, "checksum": source["checksum"]}
        print(f"Verified {name}: {source['checksum']}", flush=True)

    catalogs = {}
    for name, expected_count in (("proxy", 400), ("full", 9486)):
        stem = PROCESSED / f"fsld_{name}_catalog"
        frame = pd.read_parquet(stem.with_suffix(".parquet"))
        csv = pd.read_csv(stem.with_suffix(".csv"))
        require(len(frame) == expected_count, f"Wrong {name} catalog count: {len(frame)}")
        for column in ("sample_id", "file_path", "role"):
            require(frame[column].equals(csv[column]), f"CSV/Parquet mismatch: {name}.{column}")
        paths = [ROOT / p for p in frame.file_path]
        require(len(set(paths)) == expected_count, f"Duplicate {name} file paths")
        require(all(p.is_file() and p.stat().st_size > 0 for p in paths), f"Missing or empty {name} audio")
        require(len(list((RAW / name / "audio").glob("*.wav"))) == expected_count, f"Wrong {name} audio count")
        catalogs[name] = frame
        report[name] = {"loops": len(frame), "audio_bytes": sum(p.stat().st_size for p in paths)}

    proxy = catalogs["proxy"]
    require(proxy.role.value_counts().to_dict() == dict.fromkeys(("bass", "drums", "keys", "lead"), 100), "Unbalanced proxy")
    for row in proxy.itertuples(index=False):
        with (ROOT / row.file_path).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        require(actual == row.sample_id, f"Proxy SHA-256 mismatch: {row.file_path}")
    report["proxy"]["roles"] = proxy.role.value_counts().to_dict()

    with zipfile.ZipFile(RAW / "full/FSL10K.zip") as archive:
        members = [m for m in archive.infolist() if m.filename.startswith("audio/wav/") and m.filename.endswith(".wav")]
        require(len(members) == len(catalogs["full"]), "Archive/catalog count mismatch")
        archive_ids = set()
        for member in members:
            sid = Path(member.filename).name.split("_", 1)[0]
            archive_ids.add(sid)
            full_path = RAW / "full/audio" / f"{sid}.wav"
            require(full_path.stat().st_size == member.file_size, f"Extracted size mismatch: {full_path}")
            crc = 0
            with full_path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    crc = zlib.crc32(chunk, crc)
            require(crc == member.CRC, f"Extracted CRC mismatch: {full_path}")
        require(archive_ids == {Path(p).stem for p in catalogs['full'].file_path}, "Archive/catalog IDs differ")
    for path in proxy.file_path:
        proxy_path = ROOT / path
        full_path = RAW / "full/audio" / proxy_path.name
        require(proxy_path.read_bytes() == full_path.read_bytes(), f"Proxy/full mismatch: {proxy_path.name}")

    output = PROCESSED / "fsld_download_verification.json"
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    print(f"Saved verification report to {output}")


if __name__ == "__main__":
    main()
