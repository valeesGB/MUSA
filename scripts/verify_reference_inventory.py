#!/usr/bin/env python3
"""Verify the TASK-040 reference inventory and resource estimates offline.

The verifier checks the committed JSON against local evidence, the existing
generated-audio release and the acceptance criteria. It never performs
inference, rendering, acquisition or listening.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import sys

ROOT = Path(__file__).resolve().parents[1]
AUDIO_SUFFIXES = {'.wav', '.flac', '.mp3', '.ogg', '.m4a', '.aiff', '.aif'}

FIELD_STATUSES = {
    'supported', 'supported_with_limits', 'supported_as_intent_only',
    'supported_for_constructed_controls_only', 'supported_for_constructed_cases',
    'supported_if_computed_as_application_diagnostic',
    'supported_for_constructed_mixtures_only', 'not_independent',
    'not_supported', 'not_requested', 'not_assessed', 'not_applicable',
    'not_ground_truth', 'not_supported_for_ambiguous_cases',
}
CLAIM_STATUSES = {
    'supported', 'supported_for_constructed_controls_only',
    'supported_with_limits', 'supported_as_intent_only',
    'unsupported_without_listening_or_independent_annotation',
    'unsupported_without_listening', 'not_requested',
    'supported_if_computed_as_application_diagnostic',
    'unsupported_without_listening_or_validated_detector',
    'unsupported_without_listening_or_source_separation_validation',
    'supported_for_constructed_mixtures_only',
    'unsupported_without_independent_generated_domain_labels',
}
ACQUIRED_DISPOSITIONS = {
    'eligible_as_evaluated_material_only', 'eligible_reference_domain_annotations_with_limits',
    'instrument_identity_only_not_role_tempo', 'implementation_reference_not_ground_truth',
    'generator_provenance_not_reference', 'implementation_reference',
    'provenance_only_not_reference_truth', 'metadata_only_not_sufficient',
    'screened_out_partial_sample',
}
NON_ACQUIRED_DISPOSITIONS = {
    'not_acquired_pending_decision', 'not_acquired_pending_license_review',
    'not_acquired_eligible_pending_approval',
    'not_acquired_eligible_instrument_identity_only',
    'rejected_contamination_and_access',
}
TRUTH_SCOPES = {'physical_or_construction', 'documented_metadata',
                'perceptual', 'not_applicable'}


def require_claim_scope(value: dict, context: str) -> None:
    require_keys(value, ('physical_or_construction', 'perceptual', 'statement'),
                 f'{context} claim_scope')
    require(isinstance(value['physical_or_construction'], list),
            f'{context} claim_scope physical_or_construction must be a list')
    require(value['perceptual'] == 'not_established',
            f'{context} claim_scope must keep perceptual claims not_established')
    require(value['statement'].strip(),
            f'{context} claim_scope lacks statement')
    require('perceptual' in value['statement'].lower(),
            f'{context} claim_scope must distinguish perceptual claims')


def require_limitation_scope(limitations: list, context: str) -> None:
    require(isinstance(limitations, list) and limitations,
            f'{context} lacks limitations')
    text = ' '.join(str(item).lower() for item in limitations)
    require('perceptual' in text or 'perceived' in text,
            f'{context} limitations must distinguish perceptual claims')
    require(any(word in text for word in ('physical', 'construction', 'metadata')),
            f'{context} limitations must distinguish physical/construction truth')


def fail(message: str) -> None:
    raise ValueError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


def load_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        fail(f'cannot read JSON {path}: {exc}')
    if not isinstance(value, dict):
        fail(f'expected JSON object in {path}')
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def require_keys(value: dict, keys: tuple[str, ...], context: str) -> None:
    for key in keys:
        require(key in value, f'{context}: missing {key}')


def verify_inventory(inventory: dict) -> dict:
    require_keys(inventory, ('schema_version', 'audit_id', 'task', 'roadmap', 'issue',
                             'created', 'state', 'scope', 'release_binding',
                             'field_verifiability', 'sources', 'controls',
                             'instrument_identity_vs_function', 'acceptance_coverage',
                             'unsupported_fields', 'decisions_needed',
                             'local_evidence', 'verification'),
                 'inventory')
    require(inventory['schema_version'] == 'musa-reference-inventory-1',
            'unexpected inventory schema version')
    require(inventory['task'] == 'TASK-040' and inventory['roadmap'] == 'RM-004',
            'inventory task/roadmap mismatch')
    require(inventory['issue'] == 88, 'inventory issue mismatch')

    scope = inventory['scope']
    for key in ('automatic_only', 'human_listening', 'new_acquisition',
                'new_rendering', 'new_inference', 'new_listener_collection'):
        require(key in scope, f'scope missing {key}')
    require(scope['automatic_only'] is True, 'audit must be automatic-only')
    for key in ('human_listening', 'new_acquisition', 'new_rendering',
                'new_inference', 'new_listener_collection'):
        require(scope[key] is False, f'scope violates no-new-work rule: {key}')
    require(scope['performed'] and scope['not_performed'], 'scope must list performed/not_performed')

    fields = inventory['field_verifiability']
    require(isinstance(fields, list) and fields, 'field_verifiability must be non-empty')
    field_ids = set()
    for row in fields:
        require_keys(row, ('field', 'unit', 'machine_verifiable',
                           'independent_of_assessed_model',
                           'independent_truth', 'claim_status',
                           'verification_method', 'limitations'), 'field_verifiability')
        require(row['field'] not in field_ids, f'duplicate field {row["field"]}')
        field_ids.add(row['field'])
        require(row['claim_status'] in CLAIM_STATUSES,
                f'unknown claim status {row["claim_status"]}')
        require(row['truth_scope'] in TRUTH_SCOPES,
                f'field {row["field"]} unknown truth_scope')
        require(isinstance(row['independent_truth'], bool),
                f'field {row["field"]} independent_truth must be boolean')
        require(isinstance(row['perceptual_claim_supported'], bool),
                f'field {row["field"]} perceptual_claim_supported must be boolean')
        require(row['perceptual_claim_supported'] is False,
                f'field {row["field"]} must not claim perceptual support in this audit')
        if row['truth_scope'] == 'perceptual':
            require(row['independent_truth'] is False,
                    f'field {row["field"]} cannot claim independent perceptual truth')
        require_limitation_scope(row['limitations'], f'field {row["field"]}')
    for required in ('file_integrity', 'duration_seconds', 'tempo_bpm_constructed',
                     'tempo_bpm_annotated', 'instrument_identity', 'musical_role',
                     'perceived_timbre', 'technical_usability'):
        require(required in field_ids, f'field_verifiability missing {required}')

    sources = inventory['sources']
    require(isinstance(sources, list) and sources, 'sources must be non-empty')
    source_ids = set()
    for source in sources:
        require_keys(source, ('id', 'kind', 'title', 'access', 'license',
                              'provenance', 'fields', 'domain_coverage',
                              'uncertainty', 'contamination_risk',
                              'disposition', 'limitations'), 'source')
        require(source['id'] not in source_ids, f'duplicate source {source["id"]}')
        source_ids.add(source['id'])
        access, license, provenance = source['access'], source['license'], source['provenance']
        require_keys(access, ('status', 'acquisition_required'), f'source {source["id"]} access')
        require_keys(license, ('status', 'terms', 'evidence'), f'source {source["id"]} license')
        require_keys(provenance, ('origin',), f'source {source["id"]} provenance')
        require(isinstance(source['fields'], dict) and source['fields'],
                f'source {source["id"]} lacks fields')
        for field, status in source['fields'].items():
            require(field in field_ids, f'source {source["id"]} unknown field {field}')
            require(status in FIELD_STATUSES,
                    f'source {source["id"]} unknown field status {status}')
        require('claim_scope' in source, f'source {source["id"]} lacks claim_scope')
        require_claim_scope(source['claim_scope'], f'source {source["id"]}')
        require_limitation_scope(source['limitations'], f'source {source["id"]}')
        require(isinstance(source['uncertainty'], list) and source['uncertainty'],
                f'source {source["id"]} lacks uncertainty')
        require(isinstance(source['contamination_risk'], str) and source['contamination_risk'],
                f'source {source["id"]} lacks contamination risk')
        require(license['terms'].strip(), f'source {source["id"]} lacks license terms')
        require(isinstance(license['evidence'], list),
                f'source {source["id"]} license evidence must be a list')
        require(source['disposition'] in ACQUIRED_DISPOSITIONS | NON_ACQUIRED_DISPOSITIONS,
                f'source {source["id"]} unknown disposition {source["disposition"]}')
        if access['status'] == 'available_local':
            require(source['disposition'] in ACQUIRED_DISPOSITIONS,
                    f'available source {source["id"]} has non-acquired disposition')
            require(access.get('path'), f'available source {source["id"]} lacks path')
            require((ROOT / access['path']).exists(),
                    f'available source {source["id"]} path missing: {access["path"]}')
            require(access['acquisition_required'] is False,
                    f'available source {source["id"]} must not require acquisition')
        else:
            require(source['disposition'] in NON_ACQUIRED_DISPOSITIONS,
                    f'non-local source {source["id"]} is treated as acquired')
            require(access['acquisition_required'] is True,
                    f'non-local source {source["id"]} must require acquisition')

    controls = inventory['controls']
    require(isinstance(controls, list) and controls, 'controls must be non-empty')
    control_ids = set()
    for control in controls:
        require_keys(control, ('id', 'kind', 'title', 'status', 'resource_set',
                               'construction', 'fields', 'acquisition_required',
                               'license_dependency', 'limitations'), 'control')
        require(control['id'] not in control_ids, f'duplicate control {control["id"]}')
        control_ids.add(control['id'])
        require(control['status'] in {'proposed_not_rendered',
                                      'proposed_requires_decision'},
                f'control {control["id"]} has unexpected status')
        for field, status in control['fields'].items():
            require(field in field_ids, f'control {control["id"]} unknown field {field}')
            require(status in FIELD_STATUSES,
                    f'control {control["id"]} unknown field status {status}')
        require('claim_scope' in control, f'control {control["id"]} lacks claim_scope')
        require_claim_scope(control['claim_scope'], f'control {control["id"]}')
        require_limitation_scope(control['limitations'], f'control {control["id"]}')
        require(control['license_dependency'].strip(),
                f'control {control["id"]} lacks license dependency')
        if control['acquisition_required']:
            require(control['status'] == 'proposed_requires_decision',
                    f'control {control["id"]} acquisition requires a decision status')

    identity = inventory['instrument_identity_vs_function']
    require_keys(identity, ('statement', 'midi_program_establishes',
                            'midi_program_does_not_establish',
                            'fields_establishable_without_listening',
                            'fields_not_establishable_without_listening',
                            'consequence'), 'instrument_identity_vs_function')
    require('perceived role' in identity['statement'].lower() or
            'musical role' in identity['statement'].lower(),
            'identity/function statement must distinguish role')

    acceptance = inventory['acceptance_coverage']
    require(isinstance(acceptance, list) and len(acceptance) == 3,
            'acceptance_coverage must contain the three TASK-040 criteria')
    require({row['id'] for row in acceptance} == {'AC1', 'AC2', 'AC3'},
            'acceptance_coverage IDs must be AC1-AC3')
    for row in acceptance:
        require_keys(row, ('id', 'criterion', 'status', 'evidence'), 'acceptance_coverage')
        require(row['status'] == 'met', f'{row["id"]} is not met')
        require(isinstance(row['evidence'], list) and row['evidence'],
                f'{row["id"]} lacks evidence')

    unsupported = inventory['unsupported_fields']
    require(isinstance(unsupported, list) and unsupported, 'unsupported_fields must be non-empty')
    unsupported_ids = {row['field'] for row in unsupported}
    for required in ('musical_role', 'perceived_timbre', 'key',
                     'generated_domain_musical_accuracy'):
        require(required in unsupported_ids, f'unsupported_fields missing {required}')
    for row in unsupported:
        require_keys(row, ('field', 'status', 'reason', 'consequence'), 'unsupported_fields')
        require(row['reason'].strip() and row['consequence'].strip(),
                f'unsupported field {row["field"]} lacks reason/consequence')

    decisions = inventory['decisions_needed']
    require(isinstance(decisions, list) and len(decisions) >= 8,
            'decisions_needed must enumerate protocol-freeze decisions')
    decision_ids = set()
    for row in decisions:
        require_keys(row, ('id', 'owner_task', 'blocking', 'question',
                           'options', 'default_if_unresolved'), 'decisions_needed')
        require(row['id'] not in decision_ids, f'duplicate decision {row["id"]}')
        decision_ids.add(row['id'])
        require(row['question'].strip(), f'decision {row["id"]} lacks question')
        require(isinstance(row['options'], list) and len(row['options']) >= 2,
                f'decision {row["id"]} lacks options')
        require(row['default_if_unresolved'].strip(),
                f'decision {row["id"]} lacks default')

    evidence = inventory['local_evidence']
    require(isinstance(evidence, list) and evidence, 'local_evidence must be non-empty')
    evidence_ids = set()
    for row in evidence:
        require_keys(row, ('id', 'path', 'bytes', 'sha256', 'role'), 'local_evidence')
        require(row['id'] not in evidence_ids, f'duplicate local evidence {row["id"]}')
        evidence_ids.add(row['id'])
        path = ROOT / row['path']
        require(path.exists(), f'local evidence missing: {row["path"]}')
        if row['sha256'] is not None:
            require(sha256(path) == row['sha256'],
                    f'local evidence hash mismatch: {row["path"]}')
        if row['bytes']:
            require(path.stat().st_size == row['bytes'],
                    f'local evidence size mismatch: {row["path"]}')

    require(inventory['verification'].get('verifier') == 'scripts/verify_reference_inventory.py',
            'inventory verification verifier mismatch')
    return dict(field_count=len(fields), source_count=len(sources),
                control_count=len(controls), decision_count=len(decisions),
                evidence_count=len(evidence))


def verify_release(inventory: dict, release: Path, full: bool) -> dict:
    binding = inventory['release_binding']
    require_keys(binding, ('package_path', 'checksums_path', 'checksums_sha256',
                           'files', 'bytes', 'attempts', 'states', 'report_sha256',
                           'prompt_labels_sha256', 'verification_receipt',
                           'verified', 'inference_free_replay',
                           'original_bytes_preserved'), 'release_binding')
    require(release.resolve() == (ROOT / binding['package_path']).resolve(),
            'release package path mismatch')
    checksums_path = ROOT / binding['checksums_path']
    require(checksums_path.exists(), 'release checksums.json missing')
    require(sha256(checksums_path) == binding['checksums_sha256'],
            'release checksums.json hash mismatch')
    inventory_rows = json.loads(checksums_path.read_text())
    require(isinstance(inventory_rows, dict), 'release checksums must be an object')
    require(len(inventory_rows) == binding['files'],
            f'release file count mismatch: {len(inventory_rows)} != {binding["files"]}')
    actual_bytes = sum((release / name).stat().st_size for name in inventory_rows)
    require(actual_bytes == binding['bytes'],
            f'release checksummed bytes mismatch: {actual_bytes} != {binding["bytes"]}')
    tree_files = sum(1 for path in release.rglob('*') if path.is_file())
    tree_bytes = sum(path.stat().st_size for path in release.rglob('*') if path.is_file())
    require(tree_files == binding['tree_files_including_checksums'],
            'release tree file count mismatch')
    require(tree_bytes == binding['tree_bytes_including_checksums'],
            'release tree byte count mismatch')
    report_path = release / 'report.json'
    labels_path = release / 'prompt-labels.json'
    require(sha256(report_path) == binding['report_sha256'], 'release report hash mismatch')
    require(sha256(labels_path) == binding['prompt_labels_sha256'],
            'release prompt labels hash mismatch')
    report = json.loads(report_path.read_text())
    require(len(report['attempts']) == binding['attempts'],
            'release attempt count mismatch')
    require(report['states'] == binding['states'], 'release state counts mismatch')
    labels = json.loads(labels_path.read_text())
    require(len(labels) == binding['attempts'], 'release prompt label count mismatch')
    wavs = [name for name in inventory_rows if name.endswith('.wav')]
    require(len(wavs) == binding['wav_files'], 'release WAV count mismatch')
    require(sum((release / name).stat().st_size for name in wavs) == binding['wav_bytes'],
            'release WAV bytes mismatch')
    if full:
        for name, expected in inventory_rows.items():
            path = release / name
            require(path.is_file(), f'release file missing: {name}')
            require(sha256(path) == expected, f'release file hash mismatch: {name}')
    receipt_path = ROOT / binding['verification_receipt']
    require(receipt_path.exists(), 'release verification receipt missing')
    receipt = load_json(receipt_path)
    require(receipt.get('exit_code') == 0, 'release verification exit code is not zero')
    output = receipt.get('verifier_output', {})
    require(output.get('verified') is True, 'release verifier did not report verified')
    require(output.get('attempts') == binding['attempts'],
            'release verifier attempt count mismatch')
    require(output.get('files') == binding['files'],
            'release verifier file count mismatch')
    require(output.get('bytes') == binding['bytes'],
            'release verifier byte count mismatch')
    require(output.get('inference_free_replay') is True,
            'release verifier did not report inference-free replay')
    require(receipt['release']['checksums_sha256_before'] ==
            receipt['release']['checksums_sha256_after'] == binding['checksums_sha256'],
            'release checksums changed during verification')
    require(receipt['release']['checksums_sha256_before'] ==
            receipt['release']['checksums_sha256_after'],
            'release original bytes were not preserved')
    return dict(files=len(inventory_rows), bytes=actual_bytes,
                attempts=len(report['attempts']), full=full,
                receipt=sha256(receipt_path))


def verify_estimates(estimates: dict, inventory: dict) -> dict:
    require_keys(estimates, ('schema_version', 'audit_id', 'task', 'roadmap',
                             'issue', 'created', 'state', 'hardware_assumptions',
                             'sets', 'totals', 'held_out_grouping',
                             'instrument_coverage', 'renderers', 'budget'),
                 'resource_estimates')
    require(estimates['schema_version'] == 'musa-reference-resource-estimates-1',
            'unexpected resource estimates schema')
    require(estimates['audit_id'] == inventory['audit_id'],
            'resource estimates audit ID mismatch')
    sets = estimates['sets']
    require(isinstance(sets, list) and sets, 'resource sets must be non-empty')
    set_ids = set()
    for row in sets:
        require_keys(row, ('id', 'purpose', 'status', 'sample_size', 'audio_seconds',
                           'conditions', 'storage', 'runtime', 'acquisition_required',
                           'license_dependency', 'notes'), 'resource set')
        require(row['id'] not in set_ids, f'duplicate resource set {row["id"]}')
        set_ids.add(row['id'])
        require(isinstance(row['storage'], dict) and 'total_bytes' in row['storage'],
                f'resource set {row["id"]} lacks storage.total_bytes')
        require(row['storage']['total_bytes'] >= 0,
                f'resource set {row["id"]} has negative storage')
        require(isinstance(row['runtime'], dict) and row['runtime'],
                f'resource set {row["id"]} lacks runtime')
        require('claim_scope' in row, f'resource set {row["id"]} lacks claim_scope')
        require_claim_scope(row['claim_scope'], f'resource set {row["id"]}')
        require(isinstance(row['notes'], list) and row['notes'],
                f'resource set {row["id"]} lacks notes')
        require_limitation_scope(row['notes'], f'resource set {row["id"]}')
    control_sets = {control['resource_set'] for control in inventory['controls']}
    require(control_sets <= set_ids,
            f'controls reference unknown resource sets: {sorted(control_sets - set_ids)}')
    for required in ('timing-controls', 'midi-additive-controls',
                     'mixture-controls', 'existing-generated-release',
                     'reference-domain-annotations', 'reports'):
        require(required in set_ids, f'resource sets missing {required}')

    totals = estimates['totals']
    control_ids = ('timing-controls', 'midi-additive-controls', 'mixture-controls')
    by_id = {row['id']: row for row in sets}
    new_control_bytes = sum(by_id[name]['storage']['total_bytes'] for name in control_ids)
    report_bytes = by_id['reports']['storage']['total_bytes']
    require(totals['new_control_storage_bytes'] == new_control_bytes,
            'new_control_storage_bytes does not match resource sets')
    require(totals['total_new_storage_bytes'] == new_control_bytes + report_bytes,
            'total_new_storage_bytes does not match resource sets')
    require(totals['new_control_storage_bytes_with_fluidsynth'] ==
            new_control_bytes + 30_000_000,
            'fluidsynth storage total mismatch')
    require(totals['total_new_storage_bytes_with_fluidsynth'] ==
            new_control_bytes + 30_000_000 + report_bytes,
            'fluidsynth total storage mismatch')
    require(totals['new_control_clips'] ==
            sum(by_id[name]['sample_size'] for name in control_ids),
            'new_control_clips does not match resource sets')
    require(totals['total_evaluated_clips'] == totals['new_control_clips'] + 192,
            'total_evaluated_clips mismatch')
    require(totals['storage_budget_bytes'] >= totals['total_new_storage_bytes_with_fluidsynth'],
            'storage budget is below the estimated requirement')
    require(totals['runtime_budget_seconds'] >= 1800,
            'runtime budget is unexpectedly low')
    require(totals['gpu_required'] is False, 'resource estimate requires a GPU')
    require(totals['new_acquisition_recommended'] is False,
            'resource estimate recommends new acquisition')

    grouping = estimates['held_out_grouping']
    require_keys(grouping, ('principle', 'groups', 'split_policy',
                            'contamination_controls'), 'held_out_grouping')
    require(grouping['principle'].strip() and grouping['split_policy'].strip(),
            'held-out grouping lacks principle/split policy')
    require(isinstance(grouping['contamination_controls'], list) and
            grouping['contamination_controls'], 'contamination controls missing')

    coverage = estimates['instrument_coverage']
    require_keys(coverage, ('requested_roles', 'requested_timbres',
                            'midi_programs_per_role', 'midi_programs_total',
                            'additive_harmonic_templates', 'fsld_roles',
                            'openmic_instrument_classes', 'irmas_instrument_classes',
                            'note'), 'instrument_coverage')
    require(coverage['requested_roles'] == ['bass', 'drums', 'keys', 'lead'],
            'requested roles mismatch')
    require(len(coverage['requested_timbres']) == 8, 'expected eight requested timbres')
    require('identity' in coverage['note'].lower(),
            'instrument coverage must distinguish identity from function')

    renderers = estimates['renderers']
    require(isinstance(renderers, list) and renderers, 'renderers must be non-empty')
    for row in renderers:
        require_keys(row, ('id', 'status', 'implementation', 'license',
                           'external_asset', 'runtime_estimate_seconds',
                           'storage_bytes', 'limitations'), 'renderer')
        require(row['license'].strip(), f'renderer {row["id"]} lacks license')
        require('claim_scope' in row, f'renderer {row["id"]} lacks claim_scope')
        require_claim_scope(row['claim_scope'], f'renderer {row["id"]}')
        require_limitation_scope(row['limitations'], f'renderer {row["id"]}')

    budget = estimates['budget']
    require_keys(budget, ('storage_bytes', 'runtime_seconds', 'gpu_required',
                          'new_acquisition_recommended',
                          'optional_external_acquisition', 'notes'), 'budget')
    require(budget['storage_bytes'] >= totals['total_new_storage_bytes_with_fluidsynth'],
            'budget storage below estimate')
    require(budget['runtime_seconds'] >= 1800, 'budget runtime below estimate')
    require(budget['gpu_required'] is False, 'budget requires a GPU')
    require(budget['new_acquisition_recommended'] is False,
            'budget recommends new acquisition')
    return dict(set_count=len(sets), new_control_clips=totals['new_control_clips'],
                total_evaluated_clips=totals['total_evaluated_clips'],
                new_storage_bytes=totals['total_new_storage_bytes'],
                new_storage_bytes_with_fluidsynth=totals['total_new_storage_bytes_with_fluidsynth'],
                storage_budget_bytes=totals['storage_budget_bytes'],
                runtime_budget_seconds=totals['runtime_budget_seconds'])


def check_artifact_tree(artifact_dir: Path) -> dict:
    bad = []
    for path in artifact_dir.rglob('*'):
        if path.is_file() and path.suffix.lower() in AUDIO_SUFFIXES:
            bad.append(str(path.relative_to(ROOT)))
    require(not bad, f'audio files must not be committed in the audit artifacts: {bad}')
    return dict(files=sum(1 for path in artifact_dir.rglob('*') if path.is_file()))


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inventory', type=Path,
                        default=ROOT / 'docs/experiments/artifacts/reference-audit-v1/inventory.json')
    parser.add_argument('--resource-estimates', type=Path,
                        default=ROOT / 'docs/experiments/artifacts/reference-audit-v1/resource-estimates.json')
    parser.add_argument('--release-package', type=Path,
                        default=ROOT / 'data/releases/generated-192-v1')
    parser.add_argument('--full-release', action='store_true',
                        help='rehash every release file (slower; used for the recorded receipt)')
    parser.add_argument('--receipt', type=Path, default=None,
                        help='write a verification receipt to this path; omit for read-only verification')
    parser.add_argument('--checksums', type=Path, default=None,
                        help='write artifact checksums to this path; requires --receipt')
    args = parser.parse_args()

    inventory_path = args.inventory.resolve()
    estimates_path = args.resource_estimates.resolve()
    inventory = load_json(inventory_path)
    estimates = load_json(estimates_path)
    inventory_counts = verify_inventory(inventory)
    release_counts = verify_release(inventory, args.release_package.resolve(),
                                    args.full_release)
    estimate_counts = verify_estimates(estimates, inventory)
    artifact_dir = inventory_path.parent
    tree_counts = check_artifact_tree(artifact_dir)

    command_parts = ['python', '-m', 'scripts.verify_reference_inventory',
                     '--inventory', str(args.inventory),
                     '--resource-estimates', str(args.resource_estimates),
                     '--release-package', str(args.release_package)]
    if args.full_release:
        command_parts.append('--full-release')
    if args.receipt is not None:
        command_parts.extend(['--receipt', str(args.receipt)])
    if args.checksums is not None:
        command_parts.extend(['--checksums', str(args.checksums)])
    command = shlex.join(command_parts)
    if args.checksums is not None and args.receipt is None:
        parser.error('--checksums requires --receipt')

    receipt = dict(
        schema_version='musa-reference-inventory-verification-1',
        audit_id=inventory['audit_id'],
        task=inventory['task'],
        created=datetime.now(timezone.utc).isoformat(),
        command=command,
        mode='full' if args.full_release else 'fast',
        read_only=args.receipt is None,
        inventory_sha256=sha256(inventory_path),
        resource_estimates_sha256=sha256(estimates_path),
        release_verification_sha256=release_counts['receipt'],
        full_release_verified=args.full_release,
        checks=dict(
            inventory=inventory_counts,
            release=release_counts,
            resource_estimates=estimate_counts,
            artifact_tree=tree_counts,
            acceptance=['AC1', 'AC2', 'AC3'],
            no_new_work=['no acquisition', 'no rendering', 'no inference',
                         'no listening', 'no annotation collection']),
        limitations=[
            'Verification establishes inventory structure, local evidence hashes and release integrity.',
            'It does not establish musical accuracy, independent reference validity or upstream licensing beyond the recorded dispositions.',
            'Role and timbre accuracy remain unsupported without listening or independent perceptual annotations.'])
    if args.receipt is not None:
        write_json(args.receipt.resolve(), receipt)
        if args.checksums is not None:
            artifact_files = [inventory_path, estimates_path,
                              ROOT / inventory['release_binding']['verification_receipt'],
                              args.receipt.resolve()]
            checksums = {path.name: sha256(path) for path in artifact_files}
            write_json(args.checksums.resolve(), checksums)
    print(json.dumps(dict(verified=True, full_release_verified=args.full_release,
                          mode=receipt['mode'], read_only=receipt['read_only'],
                          inventory=inventory_counts, release=release_counts,
                          resource_estimates=estimate_counts,
                          receipt=str(args.receipt) if args.receipt is not None else None,
                          checksums=str(args.checksums) if args.checksums is not None else None),
                   sort_keys=True))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except ValueError as exc:
        print(f'reference inventory verification failed: {exc}', file=sys.stderr)
        raise SystemExit(1)
