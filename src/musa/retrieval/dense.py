"""Resumable frozen-CLAP extraction and exact cosine search.

One writer per output directory. Completed bundles are portable; cache files are
private resumable state, keyed by verified source bytes and frozen configuration.
"""
from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np

from .clap import (CHECKPOINT_NAME, DIMENSIONS, PROMPTS, compare_vectors,
                   prepare_waveform, read_audio, require_settings, settings, unit_vectors)
from .contracts import (Failure, FileReference, Manifest, configuration_hash,
                        file_hash, resolve_path, validate_artifact, write_table)


def _json(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    temporary.replace(path)


def _matrix(path, value):
    temporary = path.with_suffix('.tmp')
    with temporary.open('wb') as stream:
        np.save(stream, value, allow_pickle=False)
    temporary.replace(path)


def extract_embeddings(samples, output: Path, audio_root: Path, encoder, *,
                       code_version='unknown', catalog='proxy', max_new=None):
    """Extract or resume. max_new bounds new work for controlled interruption.

    Hash/decode every source snapshot even on cache hits. Errors remain explicit
    and are retried next run. KeyboardInterrupt propagates after prior atomic rows.
    Changing ordered samples/config/tokenizer requires a fresh output directory.
    """
    samples = list(samples)
    if len({s.sample_id for s in samples}) != len(samples):
        raise ValueError('duplicate authoritative IDs')
    config = settings()
    identity = dict(configuration=config, tokenizer_fingerprint=encoder.tokenizer_fingerprint,
                    samples=[s.model_dump(mode='json') for s in samples], catalog=catalog)
    output.mkdir(parents=True, exist_ok=True)
    state = output/'resume.json'
    if state.exists():
        if json.loads(state.read_text()) != identity:
            raise ValueError('stale or incompatible resume identity')
    else:
        if any(output.iterdir()):
            raise ValueError('nonempty output without resume identity')
        _json(state, identity)
    cache = output/'cache'; cache.mkdir(exist_ok=True)
    rows, successes, failures = [], [], []
    computed = hits = 0
    for sample in samples:
        membership = next((m for m in sample.memberships if m.catalog == catalog), None)
        key = configuration_hash(dict(audio=sample.audio_sha256, config=config,
                                      tokenizer=encoder.tokenizer_fingerprint))
        entry = cache/f'{key}.npy'
        # Corrupt cache entries must never be treated as ordinary extraction failures.
        cached = None
        if entry.exists():
            receipt = entry.with_suffix('.json')
            if receipt.exists():
                if json.loads(receipt.read_text()) != dict(key=key, sha256=file_hash(entry)):
                    raise ValueError('corrupt cache entry')
                cached = unit_vectors(np.load(entry, allow_pickle=False), rows=1)
        if cached is None and max_new is not None and computed >= max_new:
            return dict(complete=False, computed=computed, cache_hits=hits, failures=len(failures))
        try:
            if membership is None:
                raise ValueError(f'missing {catalog} membership')
            decoded, rate, _ = read_audio(resolve_path(audio_root, membership.audio_path), sample.audio_sha256)
            if cached is None:
                computed += 1
                vector = unit_vectors(encoder.audio(prepare_waveform(decoded, rate)), rows=1)
                _matrix(entry, vector.astype(np.float32))
                _json(entry.with_suffix('.json'), dict(key=key, sha256=file_hash(entry)))
            else:
                hits += 1
                vector = cached
            rows.append(vector); successes.append(sample)
        except (ValueError, OSError, RuntimeError) as exc:
            failures.append(Failure(sample_id=sample.sample_id, audio_sha256=sample.audio_sha256,
                                    reason=f'{type(exc).__name__}: {exc}'))
    matrix = np.concatenate(rows).astype(np.float32) if rows else np.empty((0,DIMENSIONS), np.float32)
    write_table(samples, output/'samples.parquet')
    # Resume identity is the provenance input and travels with the bundle.
    common = dict(extraction_configuration=config, configuration_sha256=configuration_hash(config),
                  producer='musa-dense', code_version=code_version, preprocessing=config['preprocessing'])
    sm = Manifest(kind='samples', output=FileReference(path='samples.parquet',sha256=file_hash(output/'samples.parquet')),
        inputs=[FileReference(path='resume.json',sha256=file_hash(state))],
        sample_ids=[s.sample_id for s in samples],audio_sha256=[s.audio_sha256 for s in samples],shape=[len(samples)],**common)
    _json(output/'samples.manifest.json', sm.model_dump(mode='json'))
    _json(output/'encoder.json',dict(configuration=config,tokenizer_fingerprint=encoder.tokenizer_fingerprint,
        prompts=list(PROMPTS),text_vectors=encoder.text(PROMPTS).tolist(),environment=encoder.metadata()))
    _matrix(output/'audio.npy',matrix)
    manifest = Manifest(kind='embeddings',output=FileReference(path='audio.npy',sha256=file_hash(output/'audio.npy')),
        inputs=[FileReference(path=n,sha256=file_hash(output/n)) for n in ('samples.parquet','samples.manifest.json','encoder.json')],
        sample_ids=[s.sample_id for s in successes],audio_sha256=[s.audio_sha256 for s in successes],
        shape=list(matrix.shape),dtype=str(matrix.dtype),model_identifier=CHECKPOINT_NAME,failures=failures,**common)
    _json(output/'audio.manifest.json',manifest.model_dump(mode='json'))
    load_embeddings(output)
    return dict(complete=True,computed=computed,cache_hits=hits,failures=len(failures),shape=list(matrix.shape))


def load_embeddings(root: Path):
    sm = Manifest.model_validate_json((root/'samples.manifest.json').read_text())
    manifest = Manifest.model_validate_json((root/'audio.manifest.json').read_text())
    if sm.kind != 'samples' or manifest.kind != 'embeddings':
        raise ValueError('incorrect manifest kinds')
    require_settings(sm.extraction_configuration); require_settings(manifest.extraction_configuration)
    if manifest.model_identifier != CHECKPOINT_NAME or manifest.preprocessing != settings()['preprocessing']:
        raise ValueError('incompatible embedding model/preprocessing')
    if {r.path for r in manifest.inputs} != {'samples.parquet','samples.manifest.json','encoder.json'} or len(manifest.inputs) != 3:
        raise ValueError('missing or duplicate embedding input fingerprints')
    if [r.path for r in sm.inputs] != ['resume.json']:
        raise ValueError('missing sample provenance fingerprint')
    samples = validate_artifact(sm,root)
    matrix = validate_artifact(manifest,root,samples=samples)
    unit_vectors(matrix,rows=len(matrix))
    metadata = json.loads((root/'encoder.json').read_text())
    require_settings(metadata['configuration'])
    if metadata['prompts'] != list(PROMPTS):
        raise ValueError('incompatible compatibility prompts')
    unit_vectors(np.asarray(metadata['text_vectors'],np.float32),rows=len(PROMPTS))
    identity = json.loads((root/'resume.json').read_text())
    if identity['samples'] != [s.model_dump(mode='json') for s in samples] or identity['tokenizer_fingerprint'] != metadata['tokenizer_fingerprint']:
        raise ValueError('resume/encoder/sample identity mismatch')
    require_settings(identity['configuration'])
    return samples,manifest,matrix,metadata


def verify_query_encoder(root: Path, encoder):
    _,_,_,metadata = load_embeddings(root)
    if encoder.tokenizer_fingerprint != metadata['tokenizer_fingerprint']:
        raise ValueError('incompatible tokenizer fingerprint')
    agreement = compare_vectors(np.asarray(metadata['text_vectors'],np.float32),encoder.text(PROMPTS))
    if not agreement['passed']:
        raise ValueError('incompatible text encoder vectors')
    return agreement


@dataclass(frozen=True)
class DenseHit:
    sample_id: str
    audio_path: str
    score: float


class DenseIndex:
    def __init__(self, root: Path, audio_root: Path, *, catalog='proxy'):
        self.samples,self.manifest,self.matrix,self.metadata = load_embeddings(root)
        self.audio_root,self.catalog = Path(audio_root),catalog
        self._samples = {s.sample_id:s for s in self.samples}

    def search(self, vector, *, top_k=5, candidate_ids=None):
        if type(top_k) is not int or top_k <= 0:
            raise ValueError('positive integer top_k required')
        query = unit_vectors(np.asarray(vector).reshape(1,-1),rows=1)
        allowed = set(self._samples) if candidate_ids is None else set(candidate_ids)
        if not allowed <= self._samples.keys():
            raise ValueError('unknown candidate IDs')
        scores = self.matrix.astype(np.float64) @ query[0].astype(np.float64)
        ranked = sorted(((float(score),sid) for score,sid in zip(scores,self.manifest.sample_ids) if sid in allowed),
                        key=lambda row:(-row[0],row[1]))
        hits=[]
        for score,sid in ranked[:top_k]:
            member=next((m for m in self._samples[sid].memberships if m.catalog==self.catalog),None)
            if member is None:
                raise ValueError(f'missing {self.catalog} membership: {sid}')
            path=resolve_path(self.audio_root,member.audio_path)
            if not path.is_file():
                raise ValueError(f'missing result audio: {member.audio_path}')
            hits.append(DenseHit(sid,member.audio_path,score))
        return hits
