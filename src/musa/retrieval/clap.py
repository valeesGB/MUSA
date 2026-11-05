"""Optional pinned CLAP candidate and deterministic smoke-test preprocessing.

Importing this module does not import torch or CLAP. Full-library extraction and
retrieval belong to TASK-006; this module deliberately has no index/search API.
"""
from __future__ import annotations

import io
import json
import os
from pathlib import Path
import random
from unittest.mock import patch

import numpy as np

from .contracts import Sample, configuration_hash, file_hash, resolve_path

SOURCE_REVISION = '1fd4c37df5ffbfcfbad5415c170bc66cf94c9994'
CHECKPOINT_REVISION = 'b3708341862f581175dba5c356a4ebf74a9b6651'
CHECKPOINT_NAME = 'music_audioset_epoch_15_esc_90.14.pt'
CHECKPOINT_SHA256 = 'fae3e9c087f2909c28a09dc31c8dfcdacbc42ba44c70e972b58c1bd1caf6dedd'
TOKENIZER_REVISION = 'e2da8e2f811d1448a5b465c236feacd80ffbac7b'
SAMPLE_RATE = 48000
CLIP_SAMPLES = 480000
DIMENSIONS = 512
REQUIRED_PACKAGES = {
    'numpy': '1.26.4', 'torch': '2.5.1', 'torchaudio': '2.5.1',
    'torchvision': '0.20.1', 'transformers': '4.51.3',
    'librosa': '0.11.0', 'soundfile': '0.13.1',
    'pandas': '2.2.3', 'pyarrow': '19.0.1',
}
PROMPTS = ('A bass loop.', 'A drum loop.', 'A keyboard loop.', 'A lead melody loop.')
PREPROCESSING = {
    'decode': 'soundfile float32 always_2d; reject empty/nonfinite',
    'mono': 'arithmetic channel mean float32',
    'sample_rate': SAMPLE_RATE, 'resample': 'librosa soxr_hq; fix=True; scale=False',
    'quantization': 'clip [-1,1]; multiply 32767; int16 truncation; divide 32767 float32',
    'clip_samples': CLIP_SAMPLES,
    'short': 'repeat floor(480000 / length) times; right zero pad remainder',
    'long': 'center crop; start=floor((length-480000)/2)',
}


def settings() -> dict:
    """Return a fresh serializable configuration; changes invalidate compatibility."""
    return dict(schema_version='clap-candidate-1', source_revision=SOURCE_REVISION,
                checkpoint=dict(repository='lukewys/laion_clap', revision=CHECKPOINT_REVISION,
                                filename=CHECKPOINT_NAME, sha256=CHECKPOINT_SHA256),
                architecture='HTSAT-base', fusion=False, dimensions=DIMENSIONS,
                tokenizer=dict(repository='FacebookAI/roberta-base', revision=TOKENIZER_REVISION,
                               class_name='RobertaTokenizer', max_length=77,
                               truncation=True, padding='max_length'),
                preprocessing=dict(PREPROCESSING), precision='float32', normalization='L2 rows',
                seed=42, eval=True, inference_mode=True, batch_size=1,
                deterministic_algorithms=True, allow_tf32=False, cpu_threads=1,
                packages=dict(REQUIRED_PACKAGES))


def require_settings(actual: dict) -> None:
    if actual != settings():
        raise ValueError('incompatible CLAP settings; exact candidate configuration required')


def prepare_waveform(audio: np.ndarray, sample_rate: int) -> np.ndarray:
    """Quantize once, then return exactly 480000 samples; never mutate the input."""
    import librosa

    audio = np.asarray(audio, dtype=np.float32)
    if audio.ndim not in (1, 2) or audio.size == 0 or not np.isfinite(audio).all():
        raise ValueError('empty, nonfinite or invalid audio')
    if type(sample_rate) is not int or sample_rate <= 0:
        raise ValueError('invalid audio sample rate')
    if audio.ndim == 2:
        audio = audio.mean(axis=1, dtype=np.float32)
    if sample_rate != SAMPLE_RATE:
        audio = librosa.resample(audio, orig_sr=sample_rate, target_sr=SAMPLE_RATE,
                                 res_type='soxr_hq', fix=True, scale=False)
    if not np.isfinite(audio).all() or not len(audio):
        raise ValueError('invalid resampled audio')
    audio = (np.clip(audio, -1, 1) * 32767).astype(np.int16).astype(np.float32) / 32767
    if len(audio) > CLIP_SAMPLES:
        start = (len(audio) - CLIP_SAMPLES) // 2
        audio = audio[start:start + CLIP_SAMPLES]
    elif len(audio) < CLIP_SAMPLES:
        audio = np.tile(audio, CLIP_SAMPLES // len(audio))
        audio = np.pad(audio, (0, CLIP_SAMPLES - len(audio)))
    return np.ascontiguousarray(audio, dtype=np.float32)


def read_audio(path: Path, sha256: str) -> tuple[np.ndarray, int, int]:
    """Hash and decode the same byte snapshot to prevent path-change races."""
    import hashlib
    import soundfile as sf

    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f'audio hash mismatch: {path.name}')
    audio, rate = sf.read(io.BytesIO(raw), dtype='float32', always_2d=True)
    if not audio.size or not np.isfinite(audio).all():
        raise ValueError(f'invalid audio: {path.name}')
    return audio, int(rate), len(audio)


def select_proxy(samples: list[Sample], audio_root: Path) -> tuple[list[Sample], list[dict]]:
    """First canonical ID per role x duration bucket; preserve input ordering.

    Selection is based on decoded source duration, with 10 seconds in the long
    bucket. Selected evidence distinguishes exact-length from cropped inputs.
    """
    ids = [sample.sample_id for sample in samples]
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate authoritative sample IDs')
    candidates = []
    for sample in sorted(samples, key=lambda s: s.sample_id):
        proxy = next((m for m in sample.memberships if m.catalog == 'proxy'), None)
        if proxy is None:
            continue
        _, rate, frames = read_audio(resolve_path(audio_root, proxy.audio_path), sample.audio_sha256)
        bucket = 'short' if frames / rate < 10 else 'long'
        candidates.append((sample, proxy, rate, frames, bucket))
    chosen = {}
    for sample, membership, rate, frames, bucket in candidates:
        chosen.setdefault((membership.role, bucket), (sample, membership, rate, frames, bucket))
    expected = {(role, bucket) for role in ('bass', 'drums', 'keys', 'lead') for bucket in ('short', 'long')}
    if not expected <= chosen.keys():
        raise ValueError(f'proxy lacks role/duration coverage: {sorted(expected - chosen.keys())}')
    selected = {value[0].sample_id: value for key, value in chosen.items() if key in expected}
    ordered = [sample for sample in samples if sample.sample_id in selected]
    evidence = []
    for sample in ordered:
        _, membership, rate, frames, bucket = selected[sample.sample_id]
        evidence.append(dict(sample_id=sample.sample_id, audio_sha256=sample.audio_sha256,
                             path=membership.audio_path, role=membership.role, bucket=bucket,
                             source_rate=rate, source_frames=frames, duration_seconds=frames / rate))
    if not any(row['duration_seconds'] > 10 for row in evidence):
        raise ValueError('selection must exercise long-input cropping')
    return ordered, evidence


def unit_vectors(values, *, rows: int, normalize: bool = False) -> np.ndarray:
    matrix = np.asarray(values)
    if matrix.shape != (rows, DIMENSIONS) or matrix.dtype.kind != 'f' or not np.isfinite(matrix).all():
        raise ValueError('invalid embedding dimensions, dtype or finite values')
    norms = np.linalg.norm(matrix.astype(np.float64), axis=1, keepdims=True)
    if (norms == 0).any():
        raise ValueError('zero embedding')
    if normalize:
        matrix = (matrix / norms).astype(np.float32)
    if not np.allclose(np.linalg.norm(matrix, axis=1), 1, atol=1e-5, rtol=0):
        raise ValueError('embedding is not L2 normalized within 1e-5')
    return matrix


def compare_vectors(reference, actual) -> dict:
    reference = unit_vectors(reference, rows=len(reference))
    actual = unit_vectors(actual, rows=len(reference))
    maximum = float(np.max(np.abs(reference - actual)))
    passed = bool(np.allclose(reference, actual, atol=1e-4, rtol=1e-4))
    return dict(passed=passed, max_absolute_difference=maximum, atol=1e-4, rtol=1e-4)


class ClapEncoder:
    """Strict checkpoint loading with pinned tokenizer/config and no default weights.

    Upstream's factory requests mutable roberta-base weights during construction.
    A scoped constructor override instead creates RoBERTa from the pinned config;
    strict loading below supplies every learned parameter from the CLAP checkpoint.
    Construction is sequential, not thread safe (scoped upstream class override).
    """
    def __init__(self, checkpoint: Path, *, device: str = 'cpu', configuration: dict | None = None):
        require_settings(settings() if configuration is None else configuration)
        if file_hash(checkpoint) != CHECKPOINT_SHA256:
            raise ValueError('checkpoint SHA-256 mismatch')
        import importlib.metadata
        for name, expected in REQUIRED_PACKAGES.items():
            actual = importlib.metadata.version(name).split('+')[0]
            if actual != expected:
                raise ValueError(f'incompatible {name} version: {actual}; expected {expected}')
        direct = json.loads(importlib.metadata.distribution('laion-clap').read_text('direct_url.json') or '{}')
        if direct.get('vcs_info', {}).get('commit_id') != SOURCE_REVISION:
            raise ValueError('CLAP installation does not match pinned source revision')
        os.environ['CUBLAS_WORKSPACE_CONFIG'] = ':4096:8'
        import torch
        from transformers import RobertaConfig, RobertaModel, RobertaTokenizer
        from laion_clap.clap_module import create_model
        from laion_clap.clap_module import model as model_module

        random.seed(42)
        np.random.seed(42)
        torch.manual_seed(42)
        torch.set_num_threads(1)
        torch.use_deterministic_algorithms(True)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cudnn.benchmark = False
        self.torch = torch
        self.device = torch.device(device)
        if self.device.type not in ('cpu', 'cuda'):
            raise ValueError('CLAP validation supports CPU or CUDA only')
        config = RobertaConfig.from_pretrained('FacebookAI/roberta-base', revision=TOKENIZER_REVISION)
        config._attn_implementation = 'eager'
        self.tokenizer = RobertaTokenizer.from_pretrained('FacebookAI/roberta-base', revision=TOKENIZER_REVISION)
        with patch.object(model_module.RobertaModel, 'from_pretrained',
                          side_effect=lambda *args, **kwargs: RobertaModel(config)):
            self.model, self.model_cfg = create_model('HTSAT-base', 'roberta', device='cpu',
                                                      precision='fp32', enable_fusion=False)
        # Only the verified official checkpoint is deserialized. PyTorch 2.5 loads
        # this legacy training checkpoint (including optimizer metadata).
        state = torch.load(checkpoint, map_location='cpu', weights_only=False)
        state = state.get('state_dict', state)
        if all(key.startswith('module.') for key in state):
            state = {key[7:]: value for key, value in state.items()}
        state.pop('text_branch.embeddings.position_ids', None)  # transformers >=4.31
        self.model.load_state_dict(state, strict=True)
        del state
        self.model.float().eval().to(self.device)
        self.tokenizer_fingerprint = configuration_hash({
            'vocab': self.tokenizer.get_vocab(),
            'merges': sorted((list(pair), rank) for pair, rank in self.tokenizer.bpe_ranks.items()),
            'special_tokens': self.tokenizer.special_tokens_map,
            'config': config.to_dict(),
        })

    def text(self, prompts: list[str] | tuple[str, ...]) -> np.ndarray:
        if not prompts or any(not isinstance(p, str) or not p.strip() for p in prompts):
            raise ValueError('nonblank English prompts required')
        rows = []
        with self.torch.inference_mode():
            for prompt in prompts:
                tokens = self.tokenizer([prompt], padding='max_length', truncation=True,
                                        max_length=77, return_tensors='pt')
                encoded = self.model.get_text_embedding({k: v.to(self.device) for k, v in tokens.items()})
                rows.append(encoded.cpu().numpy())
        return unit_vectors(np.concatenate(rows), rows=len(prompts), normalize=True)

    def audio(self, waveform: np.ndarray) -> np.ndarray:
        if waveform.shape != (CLIP_SAMPLES,) or waveform.dtype != np.float32 or not np.isfinite(waveform).all():
            raise ValueError('expected prepared float32 480000-sample mono waveform')
        with self.torch.inference_mode():
            data = {'waveform': self.torch.from_numpy(waveform), 'longer': self.torch.tensor([False])}
            values = self.model.get_audio_embedding([data]).cpu().numpy()
        return unit_vectors(values, rows=1, normalize=True)

    def metadata(self) -> dict:
        import importlib.metadata
        import platform
        packages = {dist.metadata['Name']: dist.version for dist in importlib.metadata.distributions()}
        direct = json.loads(importlib.metadata.distribution('laion-clap').read_text('direct_url.json') or '{}')
        if direct.get('vcs_info', {}).get('commit_id') != SOURCE_REVISION:
            raise ValueError('CLAP installation does not match pinned source revision')
        return dict(python=platform.python_version(), platform=platform.platform(), packages=packages,
                    clap_source=direct, tokenizer_fingerprint=self.tokenizer_fingerprint,
                    model_configuration=self.model_cfg, device=str(self.device),
                    cuda_runtime=self.torch.version.cuda, cudnn=self.torch.backends.cudnn.version())
