"""Versioned CPU descriptors, verified content cache and portable batch artifacts."""
from __future__ import annotations

from collections import Counter
from importlib.metadata import version
import io
import hashlib
import json
import os
from pathlib import Path
import tempfile

import librosa
import numpy as np
import soundfile as sf
from pydantic import Field, model_validator

from .contracts import (Contract, Descriptors, Manifest, Provenance,
                        configuration_hash, file_hash, resolve_path, validate_artifact, write_table)
from .contracts.models import Nonnegative, Sha256

FIELDS = ('estimated_bpm', 'chroma', 'lfer', 'spectral_centroid_hz', 'rms_mean')


def configuration() -> dict:
    """All numerical settings and relevant implementation/dependency revisions."""
    return dict(extractor='musa-acoustics-v1', revision=file_hash(Path(__file__)),
                dependencies={p: version(p) for p in ('librosa', 'numpy', 'scipy', 'soundfile', 'soxr', 'numba')},
                libsndfile=sf.__libsndfile_version__,
                decode=dict(dtype='float64', mono='channel arithmetic mean', normalize=False, trim=False),
                resample=dict(sr=22050, res_type='soxr_hq', fix=True, scale=False),
                spectral=dict(n_fft=2048, hop_length=512, win_length=2048, window='hann', center=True, pad_mode='constant'),
                tempo=dict(start_bpm=120, std_bpm=1.0, ac_size=8.0, max_tempo=320.0, aggregate='mean',
                           onset=dict(lag=1, max_size=1, detrend=False, center=True, aggregate='mean',
                                      n_mels=128, fmin=0.0, fmax=11025.0, power=2.0, htk=False, norm='slaney')),
                chroma=dict(n_chroma=12, tuning=0.0, norm='inf', base_c=True, ctroct=5.0, octwidth=2.0, aggregate='mean'),
                lfer=dict(low_hz=20.0, high_hz=250.0, denominator='20 Hz through Nyquist', aggregate='summed power'),
                centroid=dict(weight='magnitude', aggregate='mean over nonzero frames', unit='Hz'),
                rms=dict(domain='time', dtype='float64', aggregate='mean', unit='linear amplitude'))


class AudioInfo(Contract):
    original_rate: int = Field(gt=0)
    original_channels: int = Field(gt=0)
    original_frames: int = Field(gt=0)
    duration_seconds: Nonnegative


class CacheEntry(Contract):
    audio_sha256: Sha256
    configuration_sha256: Sha256
    audio: AudioInfo
    measurements: dict

    @model_validator(mode='after')
    def valid(self):
        if set(self.measurements) != set(FIELDS):
            raise ValueError('cache field coverage mismatch')
        _record('fsld:1', self.audio_sha256, self.measurements, 'cache-validation', 0)
        if self.audio.duration_seconds != self.audio.original_frames / self.audio.original_rate:
            raise ValueError('inconsistent audio metadata')
        return self


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.' + path.name)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(payload, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def _record(sample_id, sha, measurements, reference, row):
    provenance = Provenance(source='musa-acoustics-v1', reference=reference, row=row,
                            transformation='complete-loop CPU extraction; see configuration')
    return Descriptors(sample_id=sample_id, audio_sha256=sha,
                       **{f: dict(**measurements[f], provenance=provenance) for f in FIELDS})


def failure(reason):
    return dict(value=None, failure_reason=reason)


def measure(y: np.ndarray, config: dict, previous: dict | None = None) -> dict:
    """Measure preprocessed mono audio; retry failures while retaining cached successes."""
    if y.ndim != 1 or y.size == 0 or not np.isfinite(y).all():
        raise ValueError('empty, nonfinite or non-mono audio')
    results = dict(previous or {})
    sr = config['resample']['sr']
    spec = config['spectral']
    magnitude = None

    def spectrum():
        nonlocal magnitude
        if magnitude is None:
            magnitude = np.abs(librosa.stft(y, **spec))
            if not np.isfinite(magnitude).all():
                raise ValueError('nonfinite spectrum')
        return magnitude

    def compute(field):
        if field == 'rms_mean':
            return float(librosa.feature.rms(y=y, frame_length=spec['n_fft'], hop_length=spec['hop_length'],
                         center=spec['center'], pad_mode=spec['pad_mode'], dtype=np.float64).mean())
        if not np.any(y):
            raise ValueError('undefined for silence after channel averaging')
        if field == 'estimated_bpm':
            onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=spec['hop_length'],
                        n_fft=spec['n_fft'], win_length=spec['win_length'], window=spec['window'],
                        pad_mode=spec['pad_mode'], lag=1, max_size=1, detrend=False, center=True,
                        aggregate=np.mean, n_mels=128, fmin=0.0, fmax=sr/2, power=2.0, htk=False, norm='slaney')
            if len(onset) < 3 or not np.any(onset > 0):
                raise ValueError('undefined tempo: insufficient onset activity')
            settings = {k: config['tempo'][k] for k in ('start_bpm', 'std_bpm', 'ac_size', 'max_tempo')}
            return float(librosa.feature.tempo(onset_envelope=onset, sr=sr, hop_length=spec['hop_length'],
                                              aggregate=np.mean, **settings).item())
        mag = spectrum()
        if field == 'chroma':
            return librosa.feature.chroma_stft(S=mag**2, sr=sr, n_fft=spec['n_fft'], tuning=0.0,
                       n_chroma=12, norm=np.inf, base_c=True, ctroct=5.0, octwidth=2.0).mean(axis=1).tolist()
        frequencies = librosa.fft_frequencies(sr=sr, n_fft=spec['n_fft'])
        if field == 'lfer':
            power = mag**2
            denominator = power[frequencies >= 20].sum()
            if denominator == 0:
                raise ValueError('undefined LFER: zero power above 20 Hz')
            return float(power[(frequencies >= 20) & (frequencies <= 250)].sum()/denominator)
        energy = mag.sum(axis=0)
        if not np.any(energy > 0):
            raise ValueError('undefined centroid: zero spectral energy')
        return float(((frequencies[:, None]*mag).sum(axis=0)[energy > 0]/energy[energy > 0]).mean())

    for field in FIELDS:
        if field in results and results[field]['value'] is not None:
            continue
        try:
            value = compute(field)
            # Contract validation prevents NaN, infinity, wrong lengths and invalid domains.
            trial = {f: failure('not computed') for f in FIELDS}
            trial[field] = dict(value=value, failure_reason=None)
            _record('fsld:1', '0'*64, trial, 'numerical-validation', 0)
            results[field] = trial[field]
        except Exception as exc:
            results[field] = failure(f'{type(exc).__name__}: {exc}')
    return results


def extract(samples, audio_root: Path, catalog: str, cache_dir: Path, config=None):
    """Verify bytes before cache access; never cache sample identity or provenance."""
    config = config or configuration()
    config_sha = configuration_hash(config)
    stats = Counter(cache_hits=0, computations=0, field_failures=0, verified_sources=0)
    records, metadata = [], {}
    for row, sample in enumerate(samples):
        values = None
        try:
            membership = next(m for m in sample.memberships if m.catalog == catalog)
            path = resolve_path(audio_root, membership.audio_path)
            # Hash and decode the same immutable byte snapshot, avoiding hash/decode races.
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != sample.audio_sha256:
                raise ValueError('audio hash mismatch; refresh authoritative sample inputs')
            stats['verified_sources'] += 1
            cache_path = cache_dir / config_sha / (sample.audio_sha256 + '.json')
            entry = None
            try:
                candidate = CacheEntry.model_validate_json(cache_path.read_text())
                if candidate.audio_sha256 == sample.audio_sha256 and candidate.configuration_sha256 == config_sha:
                    entry = candidate
            except (OSError, ValueError):
                pass
            if entry and all(v['value'] is not None for v in entry.measurements.values()):
                values = entry.measurements
                stats['cache_hits'] += 1
            else:
                audio, original_rate = sf.read(io.BytesIO(raw), dtype='float64', always_2d=True)
                if audio.size == 0 or not np.isfinite(audio).all():
                    raise ValueError('empty or nonfinite source audio')
                info = AudioInfo(original_rate=original_rate, original_channels=audio.shape[1],
                                 original_frames=audio.shape[0], duration_seconds=audio.shape[0]/original_rate)
                mono = audio.mean(axis=1)
                if original_rate != config['resample']['sr']:
                    mono = librosa.resample(mono, orig_sr=original_rate, target_sr=config['resample']['sr'],
                                            res_type='soxr_hq', fix=True, scale=False)
                stats['computations'] += 1
                values = measure(mono, config, entry.measurements if entry else None)
                entry = CacheEntry(audio_sha256=sample.audio_sha256, configuration_sha256=config_sha,
                                   audio=info, measurements=values)
                atomic_json(cache_path, entry.model_dump())
            metadata[sample.sample_id] = entry.audio.model_dump()
        except Exception as exc:
            values = {f: failure(f'{type(exc).__name__}: {exc}') for f in FIELDS}
        stats['field_failures'] += sum(v['value'] is None for v in values.values())
        records.append(_record(sample.sample_id, sample.audio_sha256, values, config_sha, row))
    return records, metadata, dict(stats)


def run_batch(sample_manifest: Path, sample_root: Path, input_root: Path, audio_root: Path,
              catalog: str, cache_dir: Path, output_dir: Path, producer_revision: str):
    manifest = Manifest.model_validate_json(sample_manifest.read_text())
    if manifest.kind != 'samples':
        raise ValueError('expected sample artifact')
    samples = validate_artifact(manifest, sample_root, input_root=input_root)
    selected = [s for s in samples if any(m.catalog == catalog for m in s.memberships)]
    if not selected:
        raise ValueError('catalog selection is empty')
    # Refuse overlapping destinations before touching source data or artifacts.
    protected = [sample_manifest.resolve(), resolve_path(sample_root, manifest.output.path)]
    protected += [resolve_path(input_root, r.path) for r in manifest.inputs]
    protected += [resolve_path(audio_root, m.audio_path) for s in samples for m in s.memberships]
    for destination in (output_dir.resolve(), cache_dir.resolve()):
        if any(p.is_relative_to(destination) for p in protected):
            raise ValueError('destination contains protected source inputs')
    output_dir.mkdir(parents=True, exist_ok=True)
    config = configuration()
    records, metadata, stats = extract(selected, audio_root, catalog, cache_dir, config)
    table = output_dir / 'descriptors.parquet'
    fd, temporary = tempfile.mkstemp(dir=output_dir, suffix='.parquet')
    os.close(fd)
    try:
        write_table(records, Path(temporary))
        os.replace(temporary, table)
    finally:
        Path(temporary).unlink(missing_ok=True)
    # Input references are relative to sample_root, preserving the original manifest
    # fingerprint (which in turn fingerprints all audited catalog inputs).
    inputs = [dict(path=p.resolve().relative_to(sample_root.resolve()).as_posix(), sha256=file_hash(p))
              for p in (sample_manifest, resolve_path(sample_root, manifest.output.path))]
    output = Manifest(kind='descriptors', output=dict(path=table.name, sha256=file_hash(table)),
        inputs=inputs, sample_ids=[s.sample_id for s in selected], audio_sha256=[s.audio_sha256 for s in selected],
        extraction_configuration=config, configuration_sha256=configuration_hash(config), producer='musa-acoustics-v1',
        code_version=producer_revision, preprocessing=dict(catalog=catalog, audio=metadata, settings=config['decode'],
                                                          resample=config['resample']), shape=[len(records)])
    validate_artifact(output, output_dir, samples=selected, input_root=sample_root)
    atomic_json(output_dir/'descriptors.manifest.json', output.model_dump())
    summary = dict(rows=len(records), **stats, failures_by_field={f: sum(getattr(r, f).value is None for r in records) for f in FIELDS})
    atomic_json(output_dir/'summary.json', summary)
    return summary
