#!/usr/bin/env python3
"""Audit portable diagnostic bundles and compare a repeated seeded waveform."""
import argparse
from datetime import datetime, timezone
import json
import hashlib
import struct
from pathlib import Path

import numpy as np
import soundfile as sf

from musa.generated import load_bundle
from musa.generated.runner import verify_pcm
from musa.retrieval.contracts.artifacts import FileReference, file_hash


def inspect(root):
    manifest, records = load_bundle(root / 'manifest.json')
    verify_pcm(root, records)
    observations, calls = {}, []
    for log in sorted(root.glob('run-*.log')):
        for line in log.read_text().splitlines():
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if not isinstance(entry, dict) or 'runtime_observations' not in entry:
                continue
            ref = FileReference.model_validate(entry['runtime_observations'])
            for observation in json.loads(ref.verify(root).read_bytes()):
                if observation['attempt_id'] in observations:
                    raise ValueError('duplicate diagnostic execution')
                observations[observation['attempt_id']] = observation
            calls.append(dict(log=log.name, generator_calls=entry['generator_calls']))
    attempts = [r for r in records.values() if r.kind == 'attempt']
    audio = []
    for attempt in attempts:
        if attempt.state != 'usable':
            continue
        asset = records[attempt.audio_id]
        request = records[attempt.request_id]
        generator = attempt.generator
        audio.append(dict(attempt_id=attempt.attempt_id, sample_id=asset.sample_id,
            requested_role=request.requested_role, prompt=request.prompt, seed=request.seed,
            audio_sha256=asset.file.sha256, audio_path=asset.file.path,
            duration_seconds=asset.duration_seconds, frames=asset.frames,
            channels=asset.channels, sample_rate=asset.sample_rate,
            configuration_sha256=generator.configuration_sha256,
            environment_sha256=generator.environment.sha256,
            checkpoint_sha256=generator.checkpoint_sha256, checkpoint_revision=generator.revision,
            runtime=observations.get(attempt.attempt_id)))
    return dict(collection_id=manifest.collection_id,
        manifest_sha256=file_hash(root/'manifest.json'), records=len(records),
        states={s:sum(a.state==s for a in attempts) for s in
                ('scheduled','running','usable','generation_failed','decode_failed','interrupted_uncertain')},
        generator_calls_by_invocation=calls, audio=audio), records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke', type=Path, default=Path('data/generated/smoke-v1'))
    parser.add_argument('--repeat', type=Path, default=Path('data/generated/smoke-repeat-v1'))
    parser.add_argument('--primary', type=Path, default=Path('data/generated/primary-v1'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    smoke, original = inspect(args.smoke)
    repeat, repeated = inspect(args.repeat)
    primary, _ = inspect(args.primary)
    for bundle, expected in ((smoke, 4), (repeat, 1)):
        if bundle['states']['usable'] != expected or bundle['states']['scheduled'] != 48-expected:
            raise ValueError('unexpected diagnostic attempt inventory')
        if any(a['runtime'] is None for a in bundle['audio']):
            raise ValueError('missing runtime observation')
    expected_ids = {'planned-001', 'planned-013', 'planned-025', 'planned-037'}
    if {a['attempt_id'] for a in smoke['audio']} != expected_ids:
        raise ValueError('smoke must cover each declared role request exactly once')
    if {a['attempt_id'] for a in repeat['audio']} != {'planned-001'}:
        raise ValueError('unexpected repeated request')
    if sum(c['generator_calls'] for c in smoke['generator_calls_by_invocation']) != 4:
        raise ValueError('smoke call ledger does not reconcile')
    if not any(c['generator_calls'] == 0 for c in smoke['generator_calls_by_invocation']):
        raise ValueError('missing zero-call real replay')
    if sum(c['generator_calls'] for c in repeat['generator_calls_by_invocation']) != 1:
        raise ValueError('repeat call ledger does not reconcile')
    left_request = original['request-planned-001']
    right_request = repeated['request-planned-001']
    if left_request != right_request:
        raise ValueError('repeated request provenance differs')
    if original['attempt-planned-001'].generator != repeated['attempt-planned-001'].generator:
        raise ValueError('repeated generator provenance differs')
    if primary['states']['scheduled'] != 48:
        raise ValueError('primary collection was executed')
    left = original['audio-planned-001']
    right = repeated['audio-planned-001']
    a, rate_a = sf.read(left.file.verify(args.smoke), dtype='float32', always_2d=True)
    b, rate_b = sf.read(right.file.verify(args.repeat), dtype='float32', always_2d=True)
    if a.shape != b.shape or rate_a != rate_b:
        raise ValueError('repeated audio dimensions differ')
    wav_a = left.file.verify(args.smoke).read_bytes()
    wav_b = right.file.verify(args.repeat).read_bytes()
    def peak_timestamp(data):
        offset = 12
        while offset + 8 <= len(data):
            tag, size = data[offset:offset+4], struct.unpack_from('<I', data, offset+4)[0]
            if tag == b'PEAK':
                return struct.unpack_from('<I', data, offset+12)[0]
            offset += 8 + size + size % 2
        return None
    comparison = dict(attempt_id='planned-001', seed=42,
        original_peak_timestamp_unix=peak_timestamp(wav_a),
        repeated_peak_timestamp_unix=peak_timestamp(wav_b),
        differing_container_byte_offsets=[i for i,(x,y) in enumerate(zip(wav_a,wav_b)) if x!=y],
        decoded_pcm_sha256=hashlib.sha256(a.astype('<f4').tobytes()).hexdigest(),
        equal_wav_sha256=left.file.sha256==right.file.sha256,
        equal_decoded_pcm=bool(np.array_equal(a,b)),
        maximum_absolute_pcm_difference=float(np.max(np.abs(a.astype(np.float64)-b))))
    report = dict(schema_version='musa-generation-smoke-report-1',
        recorded_at=datetime.now(timezone.utc).isoformat(), smoke=smoke, repeat=repeat,
        primary=primary, repeated_seed=comparison,
        scope='Technical diagnostic only; no musical accuracy, semantic labels or classifier validation.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(comparison))


if __name__ == '__main__':
    main()
