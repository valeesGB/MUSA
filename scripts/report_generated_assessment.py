#!/usr/bin/env python3
"""Export deterministic automatic assessment; never infer reference labels."""
import argparse
from collections import Counter
import json
from pathlib import Path

if __package__:
    from scripts.audit_generated_collection import audit
else:
    from audit_generated_collection import audit
from musa.generated.artifacts import load_bundle
from musa.retrieval.contracts import file_hash

AMENDMENT = Path(__file__).resolve().parents[1] / 'benchmarks/generated-v1/automatic-assessment-amendment-v1.json'


def assess(bundle):
    bundle = Path(bundle)
    report = audit(bundle)
    manifest, records = load_bundle(bundle / 'manifest.json')
    if file_hash(bundle / 'manifest.json') != report['manifest_sha256']:
        raise ValueError('bundle changed during assessment')
    amendment = json.loads(AMENDMENT.read_bytes())
    if (manifest.protocol.sha256 != amendment['protocol_sha256'] or
            manifest.plan.sha256 != amendment['plan_sha256']):
        raise ValueError('amendment input mismatch')
    policies = {}
    for record in records.values():
        if record.kind == 'label':
            policies[record.policy.sha256] = record.policy.model_dump()
    for row in report['attempts']:
        if 'audio' not in row:
            continue
        audio_id = row['audio']['record_id']
        # Preserve complete evidence, including producer configuration and every label version.
        row['evidence_history'] = [r.model_dump(mode='json') for _, r in sorted(records.items())
                                   if getattr(r, 'audio_id', None) == audio_id]
        row['bpm_intent_comparisons'] = [dict(requested_bpm=row['request']['requested_bpm'],
            estimated_bpm=d['estimated_bpm']['value'], interpretation='intent_comparison_only')
            for d in row['descriptors'] if d.get('estimated_bpm') is not None]
    not_assessed = dict(status='not_assessed', reason='no_independent_reference')
    report.update(schema_version='musa-generated-automatic-assessment-1',
        amendment_sha256=file_hash(AMENDMENT), label_policies=policies,
        collection_matches_amendment=report['manifest_sha256'] == amendment['collection_manifest_sha256'],
        amended_acceptance_passed=report['complete'] and report['manifest_sha256'] == amendment['collection_manifest_sha256'],
        report_implementation_sha256=file_hash(Path(__file__)),
        auditor_implementation_sha256=file_hash(Path(__file__).with_name('audit_generated_collection.py')),
        technical_yield=dict(usable=report['states']['usable'], attempts=len(report['attempts']),
                             fraction=report['states']['usable']/len(report['attempts'])),
        reference_metrics={name:dict(not_assessed) for name in (
            'role_accuracy', 'role_precision_recall_f1', 'role_confusion_matrix',
            'tempo_accuracy', 'key_accuracy', 'instrument_accuracy', 'inter_annotator_agreement',
            'musical_correctness')},
        assessment_scope='pipeline_integrity_and_coverage_only')
    report['latest_label_totals'] = dict(Counter(label['state'] for row in report['attempts']
        for label in row.get('latest_labels', {}).values()))
    return report


def export(bundle, output):
    bundle, output = Path(bundle).resolve(), Path(output).resolve()
    if output.is_relative_to(bundle) or bundle.is_relative_to(output):
        raise ValueError('--output must be a separate directory outside the bundle')
    report = assess(bundle)
    output.mkdir(parents=True, exist_ok=True)
    path = output / 'assessment.json'
    path.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False)+'\n')
    markdown = ('# Automatic generated-audio assessment v1\n\n'
        f"Complete: {report['complete']}. Terminal attempts: {report['terminal_outcomes']}/48.\n\n"
        f"Technical yield: {report['technical_yield']['usable']}/48. "
        f"Duration: {report['duration_seconds']['total']} seconds; "
        f"{len(report['duration_seconds']['deviations'])} duration deviations.\n\n"
        f"Latest label states: {json.dumps(report['latest_label_totals'], sort_keys=True)}.\n\n"
        f"Role coverage: {json.dumps(report['role_prediction_coverage'], sort_keys=True)}. "
        f"Byte duplicate groups: {len(report['byte_duplicate_groups'])}.\n\n"
        'Descriptor coverage and failures, complete cosine scores, evidence histories and '
        'per-field states are in assessment.json. Requested BPM is intent only.\n\n'
        'All reference-dependent metrics: **not_assessed** '
        '(no_independent_reference). Musical accuracy remains unassessed. '
        'No minimum score, role assignment or independent validation receipt is required.\n\n'
        f"Input manifest SHA-256: `{report['manifest_sha256']}`.\n\n"
        f"Amendment SHA-256: `{report['amendment_sha256']}`.\n\n"
        f"JSON SHA-256: `{file_hash(path)}`.\n")
    (output / 'assessment.md').write_text(markdown)
    (output / 'checksums.json').write_text(json.dumps({p.name:file_hash(p) for p in
        (path, output/'assessment.md')}, indent=2, sort_keys=True)+'\n')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path, help='separate report directory')
    args = parser.parse_args()
    report = export(args.bundle, args.output)
    print(json.dumps(dict(complete=report['complete'], technical_yield=report['technical_yield'])))


if __name__ == '__main__':
    main()
