"""Atomic, integrity-checked judge execution with explicit attempt accounting."""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import io
import json
import os
import struct
from pathlib import Path
import tempfile
import time
from typing import Protocol

from .contracts import (AdapterResult, AttemptRecord, AudioAsset, ExecutionInput,
                        JudgeManifest, RunConfig, cache_key, digest, error_judgment)


class JudgeAdapter(Protocol):
    def judge(self, execution: ExecutionInput, config: RunConfig) -> AdapterResult: ...


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + '\n'
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, prefix='.', delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
        fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        tmp.unlink(missing_ok=True)


def prepare_audio(candidate_id: str, source: Path, expected_sha256: str | None,
                  processed_dir: Path) -> AudioAsset:
    """Hash a byte snapshot, decode whole <=30s, mean channels, soxr_hq 16kHz.

    A fresh source hash check precedes every reusable processed-file lookup.
    Float32 WAV output avoids normalization, quantization clipping and stereo leaks.
    """
    known_hash = expected_sha256
    try:
        raw = source.read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        if known_hash is not None and known_hash != actual:
            raise ValueError('source_audio_hash_mismatch')
        known_hash = actual
        import librosa
        import numpy as np
        import soundfile as sf
        samples, rate = sf.read(io.BytesIO(raw), dtype='float64', always_2d=True)
        if not len(samples) or rate <= 0 or not np.isfinite(samples).all():
            raise ValueError('empty_or_nonfinite_audio')
        if len(samples) / rate > 30:
            raise ValueError('input_limit_exceeds_30_seconds')
        mono = samples.mean(axis=1)
        if rate != 16000:
            mono = librosa.resample(mono, orig_sr=rate, target_sr=16000, res_type='soxr_hq')
        # libsndfile's FLOAT writer adds a PEAK chunk with wall-clock time.
        # A minimal IEEE-float RIFF envelope keeps identical waveforms byte-stable.
        pcm = mono.astype('<f4').tobytes()
        data = (b'RIFF' + struct.pack('<I', 36 + len(pcm)) + b'WAVEfmt '
                + struct.pack('<IHHIIHH', 16, 3, 1, 16000, 64000, 4, 32)
                + b'data' + struct.pack('<I', len(pcm)) + pcm)
        processed_hash = hashlib.sha256(data).hexdigest()
        target = processed_dir / f'{processed_hash}.wav'
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest() != processed_hash:
            with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
                tmp = Path(f.name)
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, target)
        return AudioAsset(candidate_id=candidate_id, source_audio_sha256=known_hash,
                          processed_audio_sha256=processed_hash, path=str(target.resolve()), status='ready')
    except FileNotFoundError:
        return AudioAsset(candidate_id=candidate_id, source_audio_sha256=known_hash,
                          processed_audio_sha256=None, path=None, status='missing', error='missing_audio')
    except Exception as exc:
        # No filenames or provider credentials in persisted failure explanations.
        code = str(exc) if isinstance(exc, ValueError) else f'audio_decode_{type(exc).__name__}'
        return AudioAsset(candidate_id=candidate_id, source_audio_sha256=known_hash,
                          processed_audio_sha256=None, path=None, status='error', error=code[:200])


def verify_assets(execution: ExecutionInput) -> str | None:
    for asset in execution.audio_assets:
        if asset.status != 'ready':
            return asset.error or 'unavailable_audio'
        try:
            data = Path(asset.path).read_bytes()
            if hashlib.sha256(data).hexdigest() != asset.processed_audio_sha256:
                return 'processed_audio_hash_mismatch'
            import numpy as np
            import soundfile as sf
            audio, rate = sf.read(io.BytesIO(data), always_2d=True)
            if rate != 16000 or audio.shape[1] != 1 or not 0 < len(audio) <= 480000 or not np.isfinite(audio).all():
                return 'invalid_processed_audio'
        except Exception:
            return 'missing_or_corrupt_processed_audio'
    return None


class Runner:
    def __init__(self, output_dir: Path, *, sleep=time.sleep, monotonic=time.monotonic):
        self.output_dir = Path(output_dir)
        self.sleep = sleep
        self.monotonic = monotonic

    @contextmanager
    def _writer(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        with (self.output_dir / '.writer.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise RuntimeError('judge output directory already has a writer') from exc
            try:
                yield
            finally:
                fcntl.flock(lock, fcntl.LOCK_UN)

    def _save(self, path: Path, manifest: JudgeManifest):
        checked = JudgeManifest.model_validate(manifest.model_dump(mode='json'))
        body = checked.model_dump(mode='json')
        atomic_json(path, {'sha256': digest(body), 'manifest': body})

    @staticmethod
    def load(path: Path) -> JudgeManifest:
        envelope = json.loads(path.read_text())
        if set(envelope) != {'sha256', 'manifest'} or digest(envelope['manifest']) != envelope['sha256']:
            raise ValueError('corrupt judge cache envelope')
        manifest = JudgeManifest.model_validate(envelope['manifest'])
        if path.stem != manifest.cache_key:
            raise ValueError('cache filename identity mismatch')
        return manifest

    def run(self, execution: ExecutionInput, config: RunConfig, adapter: JudgeAdapter) -> JudgeManifest:
        key = cache_key(execution, config)
        path = self.output_dir / f'{key}.json'
        with self._writer():
            # Validate currently supplied bytes before considering any persisted success.
            input_error = verify_assets(execution)
            if input_error:
                # Do not overwrite a previous valid result or call provider for bad input.
                result = error_judgment(execution.request, 'input_error', input_error)
                manifest = JudgeManifest(execution=execution, config=config, cache_key=key,
                    state='failed', attempts=[AttemptRecord(attempt=1, status='error', latency_seconds=0.0,
                    error=result.error, judgment=result, usage={'provider_attempted': False})])
                failure_path = self.output_dir / 'input-failures' / f'{key}.json'
                self._save(failure_path, manifest)
                return manifest
            manifest = self.load(path) if path.exists() else JudgeManifest(
                execution=execution, config=config, cache_key=key, state='pending')
            if manifest.cache_key != key:
                raise ValueError('stale cache identity')
            if manifest.state in ('complete', 'failed'):
                return manifest
            while len(manifest.attempts) < config.max_attempts:
                n = len(manifest.attempts) + 1
                start = self.monotonic()
                interrupted = error_judgment(execution.request, 'interrupted', 'Attempt did not complete', True)
                # Durable reservation accounts for SIGKILL/host crash before a response.
                attempt = AttemptRecord(attempt=n, status='interrupted', latency_seconds=0.0,
                    error=interrupted.error, judgment=interrupted,
                    usage={'provider_attempted': None})
                manifest.attempts.append(attempt)
                manifest.state = 'running'
                self._save(path, manifest)
                try:
                    result = adapter.judge(execution, config)
                    result.judgment.validate_for(execution.request)
                except (KeyboardInterrupt, SystemExit):
                    attempt.latency_seconds = max(0.0, self.monotonic() - start)
                    self._save(path, manifest)
                    raise
                except TimeoutError:
                    result = AdapterResult(judgment=error_judgment(execution.request, 'timeout', 'Adapter timed out', True), usage={'provider_attempted': True})
                except Exception as exc:
                    # Invalid parsing/contract output is permanent; retain raw text in adapters.
                    result = AdapterResult(judgment=error_judgment(execution.request, 'adapter_error', type(exc).__name__), usage={'provider_attempted': True})
                is_error = result.judgment.status == 'error'
                manifest.attempts[-1] = AttemptRecord(attempt=n, status='error' if is_error else 'ok',
                    latency_seconds=max(0.0, self.monotonic() - start), usage=result.usage,
                    error=result.judgment.error, judgment=result.judgment,
                    raw_response=result.raw_response, raw_response_ref=result.raw_response_ref)
                retryable = bool(is_error and result.judgment.error.retryable and result.judgment.error.code in {'timeout', 'connection', 'rate_limit', 'provider_5xx'})
                manifest.state = 'running' if retryable and n < config.max_attempts else 'failed' if is_error else 'complete'
                self._save(path, manifest)
                if manifest.state != 'running':
                    return manifest
                self.sleep(config.retry_backoff[n - 1])
            # Recover interruption at the attempt limit without creating extra work.
            manifest.state = 'failed'
            self._save(path, manifest)
            return manifest
