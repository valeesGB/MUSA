#!/usr/bin/env python3
"""Verify immutable audited full audio and save portable preflight evidence."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.retrieval.contracts import Manifest, configuration_hash, file_hash, resolve_path, validate_artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sample-root', type=Path, required=True)
    parser.add_argument('--audit-root', type=Path, required=True)
    parser.add_argument('--audio-root', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest_path = args.sample_root / 'samples.manifest.json'
    manifest = Manifest.model_validate_json(manifest_path.read_text())
    samples = validate_artifact(manifest, args.sample_root, input_root=args.audit_root)
    selected = [(sample, next(m for m in sample.memberships if m.catalog == 'full'))
                for sample in samples if any(m.catalog == 'full' for m in sample.memberships)]
    if len(selected) != 9486:
        raise ValueError(f'expected audited 9486 rows, found {len(selected)}')
    rows = []
    for sample, membership in selected:
        audio = resolve_path(args.audio_root, membership.audio_path)
        actual = file_hash(audio)
        if actual != sample.audio_sha256:
            raise ValueError(f'audio hash mismatch: {sample.sample_id}')
        rows.append(dict(sample_id=sample.sample_id, audio_sha256=actual,
                         audio_path=membership.audio_path, bytes=audio.stat().st_size))
    checkpoint_hash = file_hash(args.checkpoint)
    if checkpoint_hash != 'fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd':
        raise ValueError('checkpoint differs from frozen encoder v1')
    counts = Counter(row['audio_sha256'] for row in rows)
    report = dict(schema_version='1.0.0', utc=datetime.now(timezone.utc).isoformat(),
        producer_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        python=platform.python_version(), platform=platform.platform(),
        packages={name: importlib.metadata.version(name) for name in ['numpy','pandas','pyarrow','pydantic']},
        rows=len(rows), unique_ids=len({r['sample_id'] for r in rows}),
        unique_audio_hashes=len(counts), duplicate_byte_groups=sum(v > 1 for v in counts.values()),
        total_audio_bytes=sum(row['bytes'] for row in rows), source_hash_failures=0,
        sample_manifest_sha256=file_hash(manifest_path),
        ordered_id_audio_sha256=configuration_hash(rows), checkpoint_sha256=checkpoint_hash,
        audio_root_role='repository root resolving catalog-relative audio paths', samples=rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key: value for key, value in report.items() if key != 'samples'}, sort_keys=True))


if __name__ == '__main__':
    main()
