"""Pinned native FIGMA loading and full-inventory resumable exact retrieval."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import time

import numpy as np

from .contracts import file_hash, resolve_path
from .dense import _json, _matrix

REVISIONS = {
    'figma': 'ed03b15ada20dc77f7b75d338176bec8b0f42b0a',
    'muq': '0562a57814f6f8bbd9fdea0a25921a2fce1a841a',
    'e5': '274baa43b0e13e37fafa6428dbc7938e62e5c439',
}
SOURCE_REVISION = '0180a03f72fa78ff821e41af6ba045be6b9b91d2'


def vectors(value, rows=None):
    a = np.asarray(value, dtype=np.float32)
    if a.ndim != 2 or a.shape[1] != 512 or (rows is not None and len(a) != rows):
        raise ValueError('invalid FIGMA vector shape')
    if not np.isfinite(a).all() or not np.allclose(np.linalg.norm(a, axis=1), 1, atol=1e-4):
        raise ValueError('invalid FIGMA unit vectors')
    return a


def rank(matrix, ids, query, top_k=5):
    matrix = vectors(matrix, len(ids)); query = vectors(np.asarray(query).reshape(1, -1), 1)
    if len(set(ids)) != len(ids) or type(top_k) is not int or top_k < 1:
        raise ValueError('invalid ranking inventory/top_k')
    scores = matrix.astype(np.float64) @ query[0].astype(np.float64)
    return sorted(zip(ids, map(float, scores)), key=lambda x: (-x[1], x[0]))[:top_k]


def artifact_identity(root):
    root = Path(root)
    files = sorted(p for p in root.rglob('*') if p.is_file() and '.cache' not in p.parts)
    return {str(p.relative_to(root)): file_hash(p) for p in files}


class FigmaEncoder:
    def __init__(self, root, device='cuda:0'):
        import torch
        from transformers import AutoTokenizer
        root = Path(root); start = time.monotonic()
        if file_hash(root/'source/figma_model.py') != 'd268afdb4272276a54b3d6d4761ccd0dc66a8ccc2a88508a7e00d09abef518a7':
            raise ValueError('pinned FIGMA source changed')
        self.identity = dict(revisions=REVISIONS, source_revision=SOURCE_REVISION,
                             files={part:artifact_identity(root/part) for part in ("source", "models")})
        spec = importlib.util.spec_from_file_location('musa_pinned_figma', root/'source/figma_model.py')
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        # Upstream implementation, with locally pinned encoder IDs rather than floating Hub IDs.
        module.AUDIO_ENCODER = str((root/'models/muq').resolve())
        module.TEXT_ENCODER = str((root/'models/e5').resolve())
        self.model = module.Figma()
        checkpoint = torch.load(root/'models/figma/figma.ckpt', map_location='cpu', weights_only=True)
        state = checkpoint.get('state_dict', checkpoint)
        expected = self.model.state_dict()
        missing = sorted(set(expected)-set(state)); unexpected = sorted(set(state)-set(expected))
        mismatch = [k for k in set(expected)&set(state) if expected[k].shape != state[k].shape]
        self.coverage = dict(expected=len(expected), supplied=len(state), missing=missing,
                             unexpected=unexpected, shape_mismatch=sorted(mismatch))
        if missing or unexpected or mismatch:
            raise ValueError(f'FIGMA checkpoint coverage mismatch: {self.coverage}')
        self.model.load_state_dict(state, strict=True)
        del checkpoint, state
        self.device = device
        self.model.to(device).eval()
        self.tokenizer = AutoTokenizer.from_pretrained(module.TEXT_ENCODER, local_files_only=True)
        self.load_seconds = time.monotonic()-start

    def audio(self, raw):
        import librosa
        import torch
        wav, _ = librosa.load(io.BytesIO(raw), sr=24000, mono=True)
        fixed = np.zeros(240000, np.float32); fixed[:min(len(wav), len(fixed))] = wav[:len(fixed)]
        with torch.inference_mode():
            value = self.model.encode_audio(torch.from_numpy(fixed).reshape(1, 1, -1).to(self.device))
        return vectors(value.cpu().numpy(), 1)

    def text(self, texts):
        import torch
        tok = self.tokenizer(texts, return_tensors='pt', padding='max_length', truncation=True, max_length=128)
        with torch.inference_mode():
            value = self.model.encode_text({k:v.to(self.device) for k,v in tok.items()})
        return vectors(value.cpu().numpy(), len(texts))


def extract(samples, output, audio_root, encoder, max_new=None):
    """One writer, atomic per-row cache; validate sources and receipts on every resume."""
    output = Path(output); output.mkdir(parents=True, exist_ok=True)
    samples = list(samples)
    identity = dict(encoder=encoder.identity, samples=[s.model_dump(mode='json') for s in samples])
    if len({s.sample_id for s in samples}) != len(samples):
        raise ValueError('duplicate authoritative ID')
    state = output/'resume.json'
    if state.exists():
        if json.loads(state.read_text()) != identity: raise ValueError('stale extraction identity')
    else:
        if any(output.iterdir()): raise ValueError('nonempty output without identity')
        _json(state, identity)
    cache = output/'cache'; cache.mkdir(exist_ok=True)
    rows=[]; ids=[]; failures=[]; new=hits=0; start=time.monotonic()
    for s in samples:
        member = next(m for m in s.memberships if m.catalog == 'full')
        raw = resolve_path(Path(audio_root), member.audio_path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != s.audio_sha256: raise ValueError('source hash mismatch')
        entry = cache/(s.audio_sha256+'.npy'); receipt=entry.with_suffix('.json')
        if entry.exists() and receipt.exists():
            if json.loads(receipt.read_text()) != {'sha256':file_hash(entry)}: raise ValueError('cache integrity failure')
            vector=vectors(np.load(entry,allow_pickle=False),1); hits+=1
        else:
            if max_new is not None and new >= max_new:
                return dict(complete=False, computed=new, cache_hits=hits)
            new+=1
            try:
                vector=vectors(encoder.audio(raw),1)
            except (ValueError,RuntimeError,OSError) as exc:
                failures.append(dict(sample_id=s.sample_id,audio_sha256=s.audio_sha256,error=str(exc)))
                _json(output/'failures.json',failures)
                continue
            _matrix(entry,vector); _json(receipt,dict(sha256=file_hash(entry)))
        rows.append(vector); ids.append(s.sample_id)
    _json(output/'failures.json',failures)
    matrix=np.concatenate(rows) if rows else np.empty((0,512),np.float32)
    _matrix(output/'audio.npy',matrix)
    result=dict(complete=not failures,computed=new,cache_hits=hits,failures=failures,
                sample_ids=ids,inventory_rows=len(samples),shape=list(matrix.shape),
                matrix_sha256=file_hash(output/'audio.npy'),identity_sha256=file_hash(state),
                wall_seconds=time.monotonic()-start)
    _json(output/'manifest.json',result)
    return result
