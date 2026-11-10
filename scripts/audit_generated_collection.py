#!/usr/bin/env python3
"""Audit a frozen generated collection without changing its bundle or labels."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from musa.generated.artifacts import load_bundle
from musa.generated.runner import FIELDS, verify_pcm, writer
from musa.retrieval.contracts import file_hash

STATES = ('scheduled', 'running', 'usable', 'generation_failed', 'decode_failed', 'interrupted_uncertain')
DISPOSITIONS = ('unassessed', 'accepted', 'uncertain', 'rejected')


def audit(bundle):
    bundle = Path(bundle)
    with writer(bundle):
        manifest, records = load_bundle(bundle/'manifest.json')
        verify_pcm(bundle, records)
        attempts = sorted((r for r in records.values() if r.kind == 'attempt'), key=lambda r:r.attempt_id)
        families = {a.family_id: {a.family_id} for a in attempts}
        duplicates = defaultdict(list)
        inventory = []
        coverage = {f: Counter() for f in FIELDS}
        measurement_coverage = {f: Counter() for f in ('estimated_bpm', 'lfer', 'spectral_centroid_hz', 'rms_mean', 'chroma')}
        prediction_coverage = Counter()
        conditions = defaultdict(Counter)
        for attempt in attempts:
            request = records[attempt.request_id]
            condition = json.dumps({k:getattr(request, k) for k in ('requested_role', 'requested_bpm', 'requested_timbre', 'timbre_condition', 'seed')}, sort_keys=True)
            conditions[condition][attempt.state] += 1
            row = dict(attempt=attempt.model_dump(mode='json'), request=request.model_dump(mode='json'),
                       events=[records[r].model_dump(mode='json') for r in attempt.event_ids],
                       attempt_reference=manifest.records[attempt.record_id].model_dump(),
                       request_reference=manifest.records[request.record_id].model_dump())
            if attempt.audio_id:
                audio = records[attempt.audio_id]
                duplicates[audio.file.sha256].append(attempt)
                labels = {f:max((r for r in records.values() if r.kind == 'label' and r.audio_id == audio.record_id and r.field == f), key=lambda r:r.version) for f in FIELDS}
                descriptors = [r for r in records.values() if r.kind == 'descriptors' and r.audio_id == audio.record_id]
                predictions = [r for r in records.values() if r.kind == 'prediction' and r.audio_id == audio.record_id]
                # Retain all evidence histories; do not invent a chronological order for immutable analysis IDs.
                for f, label in labels.items():
                    coverage[f][label.state] += 1
                for f in measurement_coverage:
                    values = [getattr(d, f) for d in descriptors]
                    measurement_coverage[f]['originals_with_value'] += any(v is not None and v.value is not None for v in values)
                    measurement_coverage[f]['originals_with_failure'] += any(v is not None and v.value is None for v in values)
                    measurement_coverage[f]['originals_missing'] += not values or all(v is None for v in values)
                for status in ('predicted', 'abstained', 'unsupported', 'failed'):
                    prediction_coverage[status] += any(p.role.status == status for p in predictions)
                prediction_coverage['missing'] += not predictions
                row.update(audio=audio.model_dump(mode='json'), hash_verified=True, decode_verified=True,
                           duration_deviation_seconds=audio.duration_seconds-request.requested_duration_seconds,
                           latest_labels={f:l.model_dump(mode='json') for f,l in labels.items()},
                           descriptors=[dict(reference=manifest.records[d.record_id].model_dump(), **d.model_dump(mode='json', exclude={'preprocessing'})) for d in descriptors],
                           predictions=[dict(reference=manifest.records[p.record_id].model_dump(), **p.model_dump(mode='json', exclude={'producer'})) for p in predictions])
            inventory.append(row)
        groups = []
        for sha, members in sorted(duplicates.items()):
            if len(members) > 1:
                groups.append(dict(sha256=sha, attempt_ids=[a.attempt_id for a in members]))
                joined = set().union(*(families[a.family_id] for a in members))
                for family in joined:
                    families[family] = joined
        components = sorted({tuple(sorted(v)) for v in families.values()})
        terminal = all(a.state not in ('scheduled', 'running') for a in attempts)
        analyzed = all(row.get('descriptors') and row.get('predictions') for row in inventory if row['attempt']['technical_usable'])
        return dict(schema_version='musa-generated-collection-audit-1', collection_id=manifest.collection_id,
                    manifest_sha256=file_hash(bundle/'manifest.json'), plan=manifest.plan.model_dump(),
                    protocol=manifest.protocol.model_dump(), integrity_verified=True,
                    complete=terminal and analyzed, terminal_outcomes=sum(a.state not in ('scheduled','running') for a in attempts),
                    states={s:sum(a.state==s for a in attempts) for s in STATES},
                    duration_seconds=dict(total=sum(row['audio']['duration_seconds'] for row in inventory if 'audio' in row),
                        deviations=[dict(attempt_id=row['attempt']['attempt_id'], seconds=row['duration_deviation_seconds']) for row in inventory if row.get('duration_deviation_seconds', 0) != 0]),
                    requested_counts={key:dict(Counter(str(getattr(records[a.request_id], key)) for a in attempts)) for key in ('requested_role', 'requested_bpm', 'requested_timbre', 'seed', 'timbre_condition')},
                    semantic_dispositions={s:sum(a.semantic_disposition==s for a in attempts) for s in DISPOSITIONS},
                    requested_conditions=[dict(condition=json.loads(k), states=dict(v)) for k,v in sorted(conditions.items())],
                    byte_duplicate_groups=groups,
                    analysis_groups=[dict(family_ids=list(c), attempt_ids=[a.attempt_id for a in attempts if a.family_id in c]) for c in components],
                    latest_label_coverage={f:dict(c) for f,c in coverage.items()},
                    measurement_coverage={f:dict(c) for f,c in measurement_coverage.items()},
                    role_prediction_coverage=dict(prediction_coverage), attempts=inventory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    # Keep report generation from mutating the audited collection.
    if args.output.resolve().is_relative_to(args.bundle.resolve()):
        parser.error('--output must be outside the bundle')
    report = audit(args.bundle)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps({k:report[k] for k in ('complete', 'terminal_outcomes', 'states', 'manifest_sha256')}))


if __name__ == '__main__':
    main()
