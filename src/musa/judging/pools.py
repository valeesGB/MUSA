"""Deterministic blinded top-five pools, with private provenance and split quarantine."""
from __future__ import annotations

from collections import Counter
import hashlib
import io
import json
from pathlib import Path

import numpy as np
from musa.retrieval.contracts import Query, configuration_hash, file_hash, resolve_path

SYSTEMS = ('A', 'B', 'D')
SPLITS = ('development', 'pilot', 'final')


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')
    temporary.replace(path)


def audit_suite(suite, protocol):
    items = suite['queries']
    ids = [item['id'] for item in items]
    assignments = [qid for split in SPLITS for qid in protocol['splits'][split]]
    if len(set(ids)) != len(ids) or len(set(assignments)) != len(assignments) or set(ids) != set(assignments):
        raise ValueError('query IDs/splits must form an exact unique partition')
    if protocol['systems'] != list(SYSTEMS) or protocol['top_k'] != 5:
        raise ValueError('pool requires frozen A/B/D top-five protocol')
    for item in items:
        query = Query.model_validate(item['query'])
        if query.language != 'en' or query.top_k != 5 or not query.text:
            raise ValueError('pool requires English semantic queries with top_k=5')
    return dict(query_count=len(items), category_counts=dict(Counter(x['category'] for x in items)),
                schema_valid=True, inherited_role_limits='FSLD broad roles do not encode exact instruments; original query constraints preserved')


def inspect_audio(path: Path, expected: str):
    """Hash and decode the same source snapshot; never infer from extension."""
    import soundfile as sf
    if not path.is_file():
        return dict(status='missing_audio'), None
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected:
        return dict(status='corrupt_audio', reason='source_hash_mismatch', observed_sha256=digest), None
    try:
        audio, rate = sf.read(io.BytesIO(raw), dtype='float32', always_2d=True)
        if not len(audio) or not np.isfinite(audio).all() or rate <= 0:
            raise ValueError('empty/nonfinite/invalid rate')
    except Exception:
        return dict(status='corrupt_audio', reason='decode_or_numeric_failure'), None
    details = dict(status='ready', duration_seconds=len(audio)/rate,
                   sample_rate=int(rate), channel_count=audio.shape[1], frames=len(audio))
    if len(audio) > 30*rate:
        details['status'] = 'input_limit'
    return details, raw


def build_pools(suite, protocol, outcomes, samples, audio_root: Path, output: Path, provenance):
    """outcomes keyed by (query ID, system), containing ids or explicit error.

    Every query/system has exactly five private slots. Pool unit is query/audio
    SHA, not canonical sample ID. Earliest split owns each returned audio SHA,
    regardless of whether that audio subsequently passes input validation.
    """
    audit = audit_suite(suite, protocol)
    by_query = {item['id']: item for item in suite['queries']}
    expected = {(qid, system) for qid in by_query for system in SYSTEMS}
    if set(outcomes) != expected:
        raise ValueError('outcomes must cover every query/system exactly')
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError('pool output must be empty; use a new directory for regeneration')
    slots, candidates, private_candidates, audio_audit = [], {}, {}, {}
    owners = {}
    source_paths = {}
    for split in SPLITS:
        for qid in protocol['splits'][split]:
            item = by_query[qid]
            for system in SYSTEMS:
                outcome = outcomes[qid, system]
                ids = outcome.get('ids', [])
                if len(ids) > 5 or len(set(ids)) != len(ids) or (outcome.get('error') and ids):
                    raise ValueError('invalid result count/identity/error combination')
                for rank in range(1, 6):
                    slot = dict(query_id=qid, split=split, system=system, rank=rank,
                                status='failed_retrieval' if outcome.get('error') else 'empty', candidate_id=None)
                    if outcome.get('error'):
                        slot['error'] = outcome['error']
                    if rank <= len(ids):
                        sid = ids[rank-1]
                        sample = samples[sid]
                        member = next(m for m in sample.memberships if m.catalog == 'full')
                        sha = sample.audio_sha256
                        owners.setdefault(sha, split)
                        cid = 'c-' + configuration_hash(dict(seed=protocol['seed'], query_id=qid, audio_sha256=sha))[:24]
                        path = resolve_path(audio_root, member.audio_path)
                        if sha not in audio_audit or not path.is_file():
                            details, raw = inspect_audio(path, sha)
                            # Preserve authoritative first inspection, but missing copies cannot inherit success.
                            audio_audit.setdefault(sha, details)
                        else:
                            # Verify each canonical path even where byte twins share identity.
                            details, raw = inspect_audio(path, sha)
                        status = 'withheld_split_overlap' if owners[sha] != split else details['status']
                        slot.update(sample_id=sid, audio_path=member.audio_path, audio_sha256=sha,
                                    candidate_id=cid, status=status, owner_split=owners[sha])
                        source_paths.setdefault(sha, set()).add(member.audio_path)
                        if cid not in private_candidates:
                            private_candidates[cid] = dict(candidate_id=cid, query_id=qid, split=split,
                                audio_sha256=sha, status=status, owner_split=owners[sha], **{k:v for k,v in details.items() if k!='status'})
                        if status == 'ready' and cid not in candidates:
                            opaque = f'audio/{cid}.wav'
                            target = output / opaque
                            target.parent.mkdir(exist_ok=True)
                            target.write_bytes(raw)
                            query = {k:v for k,v in item['query'].items() if k not in ('language','top_k')}
                            candidates[cid] = dict(candidate_id=cid, query_id=qid, split=split,
                                                  query=query, audio_ref=opaque, audio_sha256=sha)
                    slots.append(slot)
    for sha, details in audio_audit.items():
        details['source_paths'] = sorted(source_paths[sha])
        details['owner_split'] = owners[sha]
    public = dict(schema_version='1.0.0', candidates=sorted(candidates.values(),key=lambda x:x['candidate_id']))
    private = dict(schema_version='1.0.0', slots=slots,
                   candidates=sorted(private_candidates.values(),key=lambda x:x['candidate_id']), audio=audio_audit,
                   retrieval_outcomes=[dict(query_id=qid,system=system,outcome=outcomes[qid,system])
                     for qid in by_query for system in SYSTEMS])
    count_by_split_system = {}
    for split in SPLITS:
        count_by_split_system[split] = {system: dict(Counter(x['status'] for x in slots if x['split']==split and x['system']==system)) for system in SYSTEMS}
    summary = dict(schema_version='1.0.0', query_audit=audit, ranked_slots=len(slots),
                   slot_status_counts=dict(Counter(x['status'] for x in slots)), counts_by_split_system=count_by_split_system,
                   unique_ready_units=len(candidates),ready_units_by_split=dict(Counter(x['split'] for x in candidates.values())),
                   unique_returned_audio=len(owners),human=dict(usable_sessions=0, matched_units=0,
                       state='unavailable',reason='Existing first try excluded by user; no participant records read or new human data collected'))
    write_json(output/'pool.json', public)
    write_json(output/'private-map.json',private)
    write_json(output/'summary.json',summary)
    manifest = dict(schema_version='1.0.0',provenance=provenance,
                    artifacts={name:file_hash(output/name) for name in ('pool.json','private-map.json','summary.json')},
                    audio={x['audio_ref']:x['audio_sha256'] for x in public['candidates']})
    write_json(output/'manifest.json',manifest)
    return summary
