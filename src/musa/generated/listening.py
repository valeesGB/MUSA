"""Offline blinded listener-package creation and response validation."""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import shutil
import uuid
from datetime import datetime
from collections import Counter
from pathlib import Path

from .artifacts import load_bundle
from .models import RecordAdapter
from .runner import verify_pcm
from musa.retrieval.contracts import file_hash

ROLES = ('bass', 'drums', 'keys', 'lead')
FIELDS = ('role', 'instrument', 'bpm', 'key')
PACKAGE_SCHEMA = 'musa-blinded-listening-package-1'
RESPONSE_SCHEMA = 'musa-blinded-listening-response-1'


def _write(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + '\n')


def prepare(bundle: Path, output: Path, snapshot_receipt: Path, audit_path: Path, *, seed: int | None = None):
    """Create listener and analysis packages, refusing to overwrite either."""
    bundle, output, snapshot_receipt, audit_path = map(Path, (bundle, output, snapshot_receipt, audit_path))
    listener, analysis = output / 'listener', output / 'analysis'
    if output.exists() or listener.exists() or analysis.exists():
        raise FileExistsError(f'package output already exists: {output}')
    receipt = json.loads(snapshot_receipt.read_text())
    archive = bundle.parent / 'snapshots' / Path(receipt['archive_path']).name
    if file_hash(archive) != receipt['archive_sha256']:
        raise ValueError('source snapshot archive checksum mismatch')
    manifest, records = load_bundle(bundle / 'manifest.json')
    verify_pcm(bundle, records)
    manifest_hash = file_hash(bundle / 'manifest.json')
    if manifest_hash != receipt['manifest_sha256']:
        raise ValueError('source manifest differs from audited snapshot')
    audit = json.loads(audit_path.read_text())
    if (not audit.get('complete') or not audit.get('integrity_verified') or
            audit.get('manifest_sha256') != manifest_hash):
        raise ValueError('collection audit is incomplete or does not match source snapshot')
    group_by_attempt = {attempt_id: f'analysis-group-{i:02d}'
        for i, group in enumerate(audit['analysis_groups'], 1) for attempt_id in group['attempt_ids']}
    attempts = sorted((r for r in records.values() if r.kind == 'attempt'), key=lambda r: r.attempt_id)
    usable = [a for a in attempts if a.technical_usable]
    if len(attempts) != 48 or len(usable) != 48:
        raise ValueError('TASK-035 census requires 48 attempts and every usable original')
    if seed is None:
        seed = random.SystemRandom().getrandbits(128)
    if seed < 0:
        raise ValueError('randomization seed must be nonnegative')
    rng = random.Random(seed)
    rows = []
    opaque_ids = set()
    for attempt in usable:
        audio = records[attempt.audio_id]
        opaque = f'clip-{uuid.UUID(int=rng.getrandbits(128)).hex[:16]}'
        while opaque in opaque_ids:
            opaque = f'clip-{uuid.UUID(int=rng.getrandbits(128)).hex[:16]}'
        opaque_ids.add(opaque)
        source = audio.file.verify(bundle)
        digest = file_hash(source)
        if digest != audio.file.sha256:
            raise ValueError(f'audio hash mismatch: {attempt.attempt_id}')
        rows.append((attempt, audio, opaque, source, digest))
    rng.shuffle(rows)
    listener.mkdir(parents=True)
    analysis.mkdir(parents=True)
    order = []
    mapping = []
    for index, (attempt, audio, opaque, source, digest) in enumerate(rows, 1):
        filename = f'{opaque}.wav'
        shutil.copyfile(source, listener / filename)
        order.append(opaque)
        request = records[attempt.request_id]
        predictions = [r for r in records.values()
                       if r.kind == 'prediction' and r.audio_id == audio.record_id]
        mapping.append(dict(opaque_id=opaque, source_sample_id=audio.sample_id,
                            source_attempt_id=attempt.attempt_id, source_audio_id=audio.record_id,
                            source_audio_path=audio.file.path, sha256=digest,
                            analysis_group=group_by_attempt[attempt.attempt_id],
                            requested_role=request.requested_role, requested_bpm=request.requested_bpm,
                            requested_key=request.requested_key, requested_timbre=request.requested_timbre,
                            timbre_condition=request.timbre_condition, seed=request.seed,
                            prompt=request.prompt,
                            generator=attempt.generator.model_dump(mode='json') if attempt.generator else None,
                            predictions=[r.model_dump(mode='json') for r in predictions]))
        _write(listener / f'{opaque}.response.json', empty_response(opaque))
    _write(listener / 'presentation-order.json', {'schema_version': PACKAGE_SCHEMA, 'items': order})
    (listener / 'instructions.md').write_text(INSTRUCTIONS)
    _write(analysis / 'private-mapping.json', {'schema_version': PACKAGE_SCHEMA,
           'source_manifest_sha256': manifest_hash, 'randomization_seed': seed,
           'items': mapping})
    _write(analysis / 'receipt.json', dict(schema_version=PACKAGE_SCHEMA,
           source_manifest_sha256=manifest_hash, source_archive_sha256=receipt['archive_sha256'],
           attempts=48, usable_originals=48, technical_failures=0, inclusion_probability=1.0,
           requested_condition_counts=_requested_counts(attempts, records),
           analysis_groups=len({r['analysis_group'] for r in mapping}),
           randomization_seed=seed, listener_package_sha256=_tree_hash(listener)))
    _write(analysis / 'response-schema.json', response_schema())
    os.chmod(analysis, 0o700)
    for private_file in analysis.iterdir():
        if private_file.is_file():
            os.chmod(private_file, 0o600)
    verify_package(output)
    return dict(attempts=48, usable=48, inclusion_probability=1.0,
                listener=listener, analysis=analysis, manifest_sha256=manifest_hash)


def _requested_counts(attempts, records):
    counts = {key: Counter() for key in ('role', 'bpm', 'timbre', 'seed', 'condition')}
    for a in attempts:
        r = records[a.request_id]
        counts['role'][r.requested_role] += 1
        counts['bpm'][str(r.requested_bpm)] += 1
        counts['timbre'][r.requested_timbre] += 1
        counts['seed'][str(r.seed)] += 1
        counts['condition'][r.timbre_condition] += 1
    return {k: dict(sorted(v.items())) for k, v in counts.items()}


def empty_response(opaque_id):
    return dict(schema_version=RESPONSE_SCHEMA, opaque_id=opaque_id,
        observed_at=None,
        observations=dict(role=dict(state=None, presence={r: None for r in ROLES},
              function_description='', ambiguity=None, uncertainty=''),
            instrument=dict(description='', state=None, uncertainty=''),
            bpm=dict(value=None, state=None, uncertainty=''),
            key=dict(value=None, state=None, uncertainty='')))


def response_schema():
    return {'schema_version': RESPONSE_SCHEMA, 'roles': list(ROLES),
        'presence_values': ['present', 'absent', 'unknown'],
        'field_states': ['known', 'ambiguous', 'unknown', 'out_of_taxonomy'],
        'role_state_values': ['known', 'multiple', 'ambiguous', 'unknown', 'out_of_taxonomy'],
        'required_fields': list(FIELDS), 'rule': 'All role keys are required; null means unanswered and cannot be converted.'}


INSTRUCTIONS = """# Listening instructions\n\nListen to the audio itself. Do not infer musical function from an instrument name: a guitar can play chords, and a piano can play a lead. Role means musical function: bass (low foundation), drums (rhythmic percussion), keys (chordal/harmonic accompaniment), or lead (foreground melody).\n\nFor each of bass, drums, keys and lead, explicitly choose present, absent, or unknown. Unknown means you cannot tell; absent is an affirmative judgment that the role is not audible. Describe what you hear, including non-taxonomy roles. A clip can contain multiple roles. Mark the overall role observation known, multiple, ambiguous, unknown, or out_of_taxonomy as applicable, and retain ambiguity in the text.\n\nDescribe audible instruments/timbres in ordinary words; allow multiple instruments and uncertainty. Give BPM only when you can estimate it from listening; otherwise use unknown or ambiguous and explain uncertainty. Give exact key only when you can hear/support it; do not infer key from a prompt or visual material. Leave no field blank in a completed response: use explicit unknown when needed. Never consult requested attributes, model outputs, other listeners, or source filenames.\n\nReturn one completed JSON response per clip. Do not modify opaque IDs. Independent responses must be saved unchanged; disagreements are retained for later review.\n"""


def verify_package(output: Path):
    output = Path(output)
    listener, analysis = output/'listener', output/'analysis'
    order = json.loads((listener/'presentation-order.json').read_text())['items']
    mapping = json.loads((analysis/'private-mapping.json').read_text())
    if len(order) != 48 or len(set(order)) != 48 or {r['opaque_id'] for r in mapping['items']} != set(order):
        raise ValueError('package must contain a one-to-one census of 48 clips')
    names = {p.name for p in listener.iterdir()}
    if names != {'instructions.md', 'presentation-order.json'} | {f'{x}.wav' for x in order} | {f'{x}.response.json' for x in order}:
        raise ValueError('unexpected listener package files')
    forbidden = ('synthetic:', 'requested_role', 'requested_bpm', 'requested_timbre', 'seed', 'prediction', 'prompt', 'stable-audio')
    for path in listener.iterdir():
        if path.suffix == '.wav':
            if file_hash(path) != next(x['sha256'] for x in mapping['items'] if x['opaque_id'] == path.stem):
                raise ValueError('listener audio copy differs from source bytes')
        elif path.name != 'instructions.md' and any(token in path.read_text().lower() for token in forbidden):
            raise ValueError(f'blinding content violation: {path.name}')
    for opaque in order:
        response = json.loads((listener/f'{opaque}.response.json').read_text())
        if response.get('schema_version') != RESPONSE_SCHEMA or response.get('opaque_id') != opaque:
            raise ValueError('response template identity/schema mismatch')
        if set(response.get('observations', {})) != set(FIELDS):
            raise ValueError('response template field inventory mismatch')
    receipt = json.loads((analysis/'receipt.json').read_text())
    if receipt.get('listener_package_sha256') != _tree_hash(listener):
        raise ValueError('listener package checksum mismatch')
    return True


def _tree_hash(root):
    digest = hashlib.sha256()
    for path in sorted(p for p in root.rglob('*') if p.is_file()):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(bytes.fromhex(file_hash(path)))
    return digest.hexdigest()


def validate_responses(responses, expected_ids):
    expected_ids = set(expected_ids)
    seen = set()
    for response in responses:
        if response.get('schema_version') != RESPONSE_SCHEMA:
            raise ValueError('unsupported response schema')
        opaque = response.get('opaque_id')
        if opaque not in expected_ids:
            raise ValueError('unknown opaque ID')
        if opaque in seen:
            raise ValueError('duplicate response')
        seen.add(opaque)
        from datetime import datetime
        try:
            timestamp = datetime.fromisoformat(response['observed_at'].replace('Z', '+00:00'))
            if timestamp.tzinfo is None:
                raise ValueError
        except (KeyError, AttributeError, ValueError):
            raise ValueError('observed_at must be an ISO timestamp with timezone')
        obs = response.get('observations', {})
        presence = obs.get('role', {}).get('presence', {})
        if set(presence) != set(ROLES) or any(v not in ('present', 'absent', 'unknown') for v in presence.values()):
            raise ValueError('all four role observations must be explicit')
        for field in FIELDS:
            if field != 'role' and obs.get(field, {}).get('state') not in ('known', 'ambiguous', 'unknown', 'out_of_taxonomy'):
                raise ValueError(f'{field} needs an explicit state')
        role_state = obs['role'].get('state')
        if role_state not in ('known', 'multiple', 'ambiguous', 'unknown', 'out_of_taxonomy'):
            raise ValueError('role needs an explicit state')
        present = [r for r, v in presence.items() if v == 'present']
        if role_state == 'known' and len(present) != 1: raise ValueError('known role needs exactly one present role')
        if role_state == 'multiple' and len(present) < 2: raise ValueError('multiple roles need at least two present roles')
        bpm = obs['bpm']
        if bpm.get('state') == 'known' and (isinstance(bpm.get('value'), bool) or
                not isinstance(bpm.get('value'), (int, float)) or not math.isfinite(bpm['value']) or bpm['value'] <= 0):
            raise ValueError('known BPM must be finite and positive')
        if bpm.get('state') != 'known' and bpm.get('value') is not None:
            raise ValueError('uncertain or unknown BPM cannot carry a scalar value')
        key = obs['key']
        if key.get('state') == 'known' and not isinstance(key.get('value'), str):
            raise ValueError('known key must be text')
        if key.get('state') != 'known' and key.get('value') is not None:
            raise ValueError('uncertain or unknown key cannot carry a scalar value')
        instrument = obs['instrument']
        if instrument.get('state') == 'known' and not instrument.get('description', '').strip():
            raise ValueError('known instrument needs a description')
    return seen


def validate_resource_addendum(addendum):
    """Require an explicit completed approval record before response conversion."""
    required = ('method', 'listener_competence', 'ratings_per_item', 'adjudication', 'budget')
    if addendum.get('status') != 'approved' or any(
            not isinstance(addendum.get(key), (str, int, float)) or
            not str(addendum[key]).strip() or str(addendum[key]).strip().upper() == 'TODO'
            for key in required):
        raise ValueError('conversion requires a completed approved resource addendum')
    return True


def convert_responses(responses, mapping, resource_reference, observer, method):
    """Create Annotation records after caller verifies an approved addendum resource."""
    rows = mapping['items'] if isinstance(mapping, dict) else mapping
    by_opaque = {r['opaque_id']: r for r in rows}
    validate_responses(responses, by_opaque)
    converted = []
    for response in responses:
        item = by_opaque[response['opaque_id']]
        obs = response['observations']
        role = obs['role']; present = [r for r in ROLES if role['presence'][r] == 'present']
        role_state = role['state']; role_value = present[0] if role_state == 'known' else None
        role_id = f"ann-{hashlib.sha256((observer+'-'+response['opaque_id']+'-role').encode()).hexdigest()[:24]}"
        converted.append(dict(kind='annotation', record_id=role_id, sample_id=item['source_sample_id'], audio_id=item['source_audio_id'],
            audio_sha256=item['sha256'], field='role', value=role_value, observer=observer, method=method,
            resource_addendum=resource_reference, observed_at=datetime.fromisoformat(response['observed_at'].replace('Z', '+00:00')), audio_only=True,
            state=role_state, roles=present, role_presence=role['presence'],
            raw_observation=role.get('function_description') or role_state,
            uncertainty=role.get('uncertainty') or None))
        for field in ('instrument', 'bpm', 'key'):
            value = obs[field]
            val = (value.get('description') if field == 'instrument' else value.get('value')) if value['state'] == 'known' else None
            rid = f"ann-{hashlib.sha256((observer+'-'+response['opaque_id']+'-'+field).encode()).hexdigest()[:24]}"
            state = value['state']
            if field == 'instrument' and state == 'known' and not isinstance(val, str): raise ValueError('instrument description must be text')
            converted.append(dict(kind='annotation', record_id=rid, sample_id=item['source_sample_id'], audio_id=item['source_audio_id'],
                audio_sha256=item['sha256'], field=field, value=val, observer=observer, method=method,
                resource_addendum=resource_reference, observed_at=datetime.fromisoformat(response['observed_at'].replace('Z', '+00:00')), audio_only=True,
                state=state, raw_observation=value.get('description') or (str(val) if val is not None else state),
                uncertainty=value.get('uncertainty') or None))
    return [RecordAdapter.validate_python(row).model_dump(mode='json') for row in converted]
