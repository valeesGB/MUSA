"""Single-writer, immutable-object generation with an atomic manifest commit point."""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import tempfile

import numpy as np
import soundfile as sf

from musa.retrieval.contracts.artifacts import FileReference, file_hash
from .artifacts import Manifest, load_bundle
from .models import Attempt, Audio, Event, FieldLabel, Generator, Request
from .plan import validate

FUNCTIONS = {
    'bass': 'a low-register bass line providing the harmonic foundation',
    'drums': 'a percussion pattern providing the rhythmic pulse',
    'keys': 'chordal accompaniment providing harmonic support',
    'lead': 'a foreground melodic line carrying the main melody',
}
FIELDS = ('role', 'bpm', 'key', 'instrument', 'lfer', 'spectral_centroid_hz', 'rms_mean')


def prompt(row):
    if row.get('prompt_template', 'A') == 'B':
        return (f"Create ten seconds of instrumental music at {row['requested_bpm']} BPM. "
                f"Use only one isolated {row['requested_timbre']} part, performing "
                f"{FUNCTIONS[row['requested_role']]}. No singing or speech; "
                "exclude all other instruments and accompaniment.")
    return (f"Instrumental only. A single isolated {row['requested_timbre']} part: "
            f"{FUNCTIONS[row['requested_role']]}. Tempo: {row['requested_bpm']} BPM. "
            'No vocals, no other instruments, no full arrangement.')


@contextmanager
def writer(root):
    root.mkdir(parents=True, exist_ok=True)
    with (root / '.writer.lock').open('a') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError('another writer holds this bundle') from exc
        yield


def durable(path, data):
    """Publish bytes only after fsync; fsync the directory after rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.pending-')
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def object_file(root, data, suffix):
    import hashlib
    sha = hashlib.sha256(data).hexdigest()
    relative = f'objects/{sha}{suffix}'
    path = root / relative
    if path.exists():
        if file_hash(path) != sha:
            raise ValueError('immutable object hash disagreement')
    else:
        durable(path, data)
    return FileReference(path=relative, sha256=sha)


def commit(root, manifest, records):
    refs = {rid: object_file(root, r.model_dump_json().encode(), '.json')
            for rid, r in records.items()}
    candidate = Manifest(**{**manifest.model_dump(), 'records': refs})
    # Validate the complete candidate before changing the public commit point.
    from .artifacts import validate_records
    validate_records(candidate, records, json.loads(candidate.plan.verify(root).read_bytes()), root)
    durable(root / 'manifest.json', candidate.model_dump_json(indent=2).encode())
    return candidate


def initialize(root: Path, repo: Path, collection_id: str, *, expansion=False):
    with writer(root):
        if (root / 'manifest.json').exists():
            raise FileExistsError('bundle already initialized; use resume')
        plan = repo / ('benchmarks/generated-expansion-v1/attempt-plan.json' if expansion else 'benchmarks/generated-v1/attempt-plan.json')
        if expansion:
            from .artifacts import EXPANSION_PLAN_SHA256
            if file_hash(plan) != EXPANSION_PLAN_SHA256:
                raise ValueError('expansion plan checksum mismatch')
        else:
            validate(plan)
        plan_ref = object_file(root, plan.read_bytes(), '.json')
        protocol = object_file(root, (repo / 'docs/evaluation/generated-audio-protocol-v1.md').read_bytes(), '.md')
        records = {}
        for row in json.loads(plan.read_bytes())['attempts']:
            aid = row['attempt_id']
            request = Request(record_id=f'request-{aid}', **row, prompt=prompt(row))
            attempt = Attempt(record_id=f'attempt-{aid}', sample_id=f'synthetic:{collection_id}:{aid}',
                              attempt_id=aid, request_id=request.record_id,
                              family_id=row['family_id'], state='scheduled')
            records.update({r.record_id: r for r in (request, attempt)})
        manifest = Manifest(collection_id=collection_id, release_version='generation-v1',
                            plan=plan_ref, protocol=protocol,
                            records={'initial': plan_ref})
        commit(root, manifest, records)


def verify_pcm(root, records):
    for audio in records.values():
        if not isinstance(audio, Audio):
            continue
        path = audio.file.verify(root)
        pcm, rate = sf.read(path, dtype='float32', always_2d=True)
        info = sf.info(path)
        if (pcm.shape != (audio.frames, audio.channels) or rate != audio.sample_rate
                or not np.isfinite(pcm).all() or info.subtype != 'FLOAT'
                or abs(len(pcm) / rate - audio.duration_seconds) > 1e-6):
            raise ValueError('decoded PCM disagrees with audio receipt')


def execute(root: Path, generator: Generator, generate, limit: int, *, attempt_ids=None, hook=lambda stage: None):
    """generate(Request) -> (frames×channels float32 PCM, sample rate).

    BaseException is intentionally uncaught: after an interrupted running commit,
    resume records uncertainty and never calls the generator for that attempt again.
    hook is a fault-injection seam used by crash tests.
    """
    if limit < 0:
        raise ValueError('limit must be nonnegative')
    with writer(root):
        manifest, records = load_bundle(root / 'manifest.json')
        verify_pcm(root, records)
        generator.environment.verify(root)
        attempts = [r for r in records.values() if isinstance(r, Attempt)]
        for attempt in attempts:
            if attempt.generator is not None and attempt.generator != generator:
                raise ValueError('changed generator/configuration/environment/device')
        if attempt_ids is not None and not set(attempt_ids) <= {a.attempt_id for a in attempts}:
            raise ValueError('unknown selected attempt ID')
        def transition(attempt, state, reason=None, output=None, audio_id=None):
            seq = len(attempt.event_ids)
            event = Event(record_id=f'event-{attempt.attempt_id}-{seq}', sample_id=attempt.sample_id,
                          sequence=seq, occurred_at=datetime.now(timezone.utc), state=state,
                          reason=reason, output=output)
            updated = Attempt(**{**attempt.model_dump(), 'state': state, 'generator': generator,
                'event_ids': [*attempt.event_ids, event.record_id], 'audio_id': audio_id,
                'technical_usable': state == 'usable'})
            records[event.record_id] = event
            records[attempt.record_id] = updated
            return updated
        # Recover every uncertain operation even for a zero-budget verification run.
        for attempt in attempts:
            if attempt.state == 'running':
                transition(attempt, 'interrupted_uncertain', 'Writer stopped after running commit; artifacts retained, no automatic retry.')
        manifest = commit(root, manifest, records)
        calls = 0
        for old in attempts:
            attempt = records[old.record_id]
            if (attempt.state != 'scheduled' or calls >= limit
                    or (attempt_ids is not None and attempt.attempt_id not in attempt_ids)):
                continue
            attempt = transition(attempt, 'running')
            manifest = commit(root, manifest, records)
            hook('running_committed')
            calls += 1
            try:
                pcm, rate = generate(records[attempt.request_id])
            except Exception as exc:
                transition(attempt, 'generation_failed', f'{type(exc).__name__}: {exc}')
                manifest = commit(root, manifest, records)
                continue
            hook('generated')
            try:
                if (not isinstance(rate, int) or isinstance(rate, bool) or rate <= 0
                        or not isinstance(pcm, np.ndarray) or pcm.dtype != np.float32
                        or pcm.ndim != 2 or not all(pcm.shape) or not np.isfinite(pcm).all()):
                    raise ValueError('expected finite nonempty frames×channels float32 PCM and positive sample rate')
                import io
                stream = io.BytesIO()
                sf.write(stream, pcm, rate, format='WAV', subtype='FLOAT')
                data = stream.getvalue()
                decoded, decoded_rate = sf.read(io.BytesIO(data), dtype='float32', always_2d=True)
                if decoded_rate != rate or not np.array_equal(decoded, pcm):
                    raise ValueError('floating WAV round-trip disagreement')
            except Exception as exc:
                transition(attempt, 'decode_failed', f'{type(exc).__name__}: {exc}')
                manifest = commit(root, manifest, records)
                continue
            output = object_file(root, data, '.wav')
            hook('audio_published')
            audio = Audio(record_id=f'audio-{attempt.attempt_id}', sample_id=attempt.sample_id,
                file=output, sample_rate=rate, channels=pcm.shape[1], frames=pcm.shape[0],
                duration_seconds=pcm.shape[0] / rate, finite_pcm_verified=True)
            records[audio.record_id] = audio
            for field in FIELDS:
                label = FieldLabel(record_id=f'label-{attempt.attempt_id}-{field}',
                    sample_id=attempt.sample_id, audio_id=audio.record_id, audio_sha256=output.sha256,
                    field=field, value=None, source='none', state='unresolved', evidence_ids=[],
                    policy=manifest.protocol, eligible=False,
                    exclusion_reasons=['independent_evidence_unavailable'], version=1)
                records[label.record_id] = label
            transition(attempt, 'usable', output=output, audio_id=audio.record_id)
            manifest = commit(root, manifest, records)
            hook('terminal_committed')
        return {'generator_calls': calls, 'states': {state: sum(isinstance(r, Attempt) and r.state == state for r in records.values())
                for state in ('scheduled', 'running', 'usable', 'generation_failed', 'decode_failed', 'interrupted_uncertain')}}
