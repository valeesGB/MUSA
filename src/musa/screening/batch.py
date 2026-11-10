"""One-writer batch ledger with content-addressed, validated numerical cache."""
import json
import os
import tempfile
from pathlib import Path

from musa.retrieval.clap import prepare_waveform, read_audio
from musa.retrieval.contracts import Manifest, configuration_hash, file_hash, resolve_path, validate_artifact
from .models import Prediction, Producer, RolePrediction
from .roles import RoleScorer, failed


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.pending-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def load_inputs(sample_manifest, descriptor_manifest, input_root, sample_input_root=None):
    sm = Manifest.model_validate_json(sample_manifest.read_text())
    dm = Manifest.model_validate_json(descriptor_manifest.read_text())
    if sm.kind != 'samples' or dm.kind != 'descriptors':
        raise ValueError('wrong input artifact kinds')
    samples = validate_artifact(sm, sample_manifest.parent, input_root=sample_input_root or input_root)
    selected = set(dm.sample_ids)
    if not selected <= {s.sample_id for s in samples}:
        raise ValueError('unknown descriptor sample IDs')
    samples = [s for s in samples if s.sample_id in selected]
    descriptors = validate_artifact(dm, descriptor_manifest.parent, samples=samples, input_root=input_root)
    return samples, descriptors


def predict_batch(samples, descriptors, audio_root, cache, output, encoder, producer, *, catalog='proxy'):
    samples, descriptors = list(samples), list(descriptors)
    ids = [s.sample_id for s in samples]
    by_id = {d.sample_id: d for d in descriptors}
    if len(set(ids)) != len(ids) or len(by_id) != len(descriptors) or set(ids) != set(by_id):
        raise ValueError('duplicate, missing or unknown IDs')
    if any(s.audio_sha256 != by_id[s.sample_id].audio_sha256 for s in samples):
        raise ValueError('descriptor audio hash disagreement')
    scorer = RoleScorer(encoder)
    if producer.configuration != scorer.configuration:
        raise ValueError('unknown or incompatible producer policy')
    # Reject inventory/hash disagreements before numerical inference, including cache hits.
    paths = []
    for sample in samples:
        membership = next((m for m in sample.memberships if m.catalog == catalog), None)
        if membership is None:
            raise ValueError('missing catalog membership')
        path = resolve_path(audio_root, membership.audio_path)
        if path.exists() and file_hash(path) != sample.audio_sha256:
            raise ValueError('audio hash disagreement')
        paths.append(path)
    cache.mkdir(parents=True, exist_ok=True)
    predictions, hits, computed = [], 0, 0
    for sample, path in zip(samples, paths):
        key = configuration_hash(dict(audio_sha256=sample.audio_sha256, producer=producer.configuration_sha256))
        entry = cache / f'{key}.json'
        try:
            audio, rate, _ = read_audio(path, sample.audio_sha256)
            role = None
            if entry.exists():
                try:
                    payload = json.loads(entry.read_text())
                    if set(payload) != {'key', 'role', 'sha256'} or payload['key'] != key or payload['sha256'] != configuration_hash(payload['role']):
                        raise ValueError('invalid cache receipt')
                    role = RolePrediction.model_validate(payload['role'])
                    if role.status != 'abstained' or role.reason != scorer.configuration['reason'] or role.score_semantics != 'cosine_similarity' or role.reference_domain_validation_receipt is not None or role.generated_domain_validation_receipt is not None:
                        raise ValueError('invalid cached policy')
                    hits += 1
                except (ValueError, TypeError, KeyError):
                    role = None  # corrupt/incomplete entries are recomputed, never trusted
            if role is None:
                role = scorer.score(prepare_waveform(audio, rate))
                computed += 1
                value = role.model_dump(mode='json')
                atomic_json(entry, dict(key=key, role=value, sha256=configuration_hash(value)))
        except (ValueError, OSError, RuntimeError) as exc:
            role = failed(f'{type(exc).__name__}: {exc}')
        predictions.append(Prediction(sample_id=sample.sample_id, audio_sha256=sample.audio_sha256,
                                      producer=producer, role=role, descriptors=by_id[sample.sample_id]))
    records = [p.model_dump(mode='json') for p in predictions]
    digest = configuration_hash({'records': records})
    name = f'predictions-{digest}.json'
    atomic_json(output/name, records)
    manifest = dict(schema_version='musa-screening-ledger-1', output=dict(path=name, sha256=file_hash(output/name)),
                    sample_ids=ids, audio_sha256=[s.audio_sha256 for s in samples], producer=producer.model_dump(mode='json'))
    atomic_json(output/'manifest.json', manifest)  # commit marker published last
    return dict(records=len(records), computed=computed, cache_hits=hits,
                failures=sum(p.role.status == 'failed' for p in predictions), manifest_sha256=file_hash(output/'manifest.json'))


def load_predictions(output):
    manifest = json.loads((output/'manifest.json').read_text())
    path = resolve_path(output, manifest['output']['path'])
    if file_hash(path) != manifest['output']['sha256']:
        raise ValueError('prediction checksum mismatch')
    rows = [Prediction.model_validate(r) for r in json.loads(path.read_text())]
    ids = [r.sample_id for r in rows]
    if len(set(ids)) != len(ids) or ids != manifest['sample_ids'] or [r.audio_sha256 for r in rows] != manifest['audio_sha256']:
        raise ValueError('prediction ledger identity disagreement')
    producer = Producer.model_validate(manifest['producer'])
    if any(r.producer != producer for r in rows):
        raise ValueError('prediction producer disagreement')
    return rows
