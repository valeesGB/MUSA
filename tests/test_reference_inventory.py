"""TASK-040 reference inventory and resource-estimate verification."""
import copy
import hashlib
import json
from pathlib import Path

import pytest

from scripts import verify_reference_inventory as verifier

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / 'docs/experiments/artifacts/reference-audit-v1'


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def field(field_id, status='supported'):
    return dict(field=field_id, unit='unit', machine_verifiable=True,
                independent_of_assessed_model=True,
                independent_truth=True, claim_status=status,
                truth_scope='physical_or_construction',
                perceptual_claim_supported=False,
                verification_method='test method',
                limitations=['Physical/construction truth only; no perceptual claim is established.'])


def source(source_id, status='available_local', disposition='eligible_as_evaluated_material_only',
           path='data/source', acquisition=False):
    return dict(id=source_id, kind='test', title='test source',
                access=dict(status=status, path=path, bytes=0,
                            acquisition_required=acquisition),
                license=dict(status='test', terms='test terms', evidence=[]),
                provenance=dict(origin='test origin'),
                fields=dict(duration_seconds='supported'),
                domain_coverage=dict(rows=1), uncertainty=['test uncertainty'],
                contamination_risk='test risk', disposition=disposition,
                claim_scope=dict(physical_or_construction=['test fact'],
                                 perceptual='not_established',
                                 statement='Physical/construction facts only; no perceptual claim.'),
                limitations=['Physical/construction truth only; no perceptual claim is established.'])


def decision(index):
    return dict(id=f'D{index}', owner_task='TASK-041', blocking=True,
                question='test question', options=['a', 'b'],
                default_if_unresolved='test default')


def build_inventory(root: Path, release: Path) -> dict:
    checksums = json.loads((release / 'checksums.json').read_text())
    report = json.loads((release / 'report.json').read_text())
    labels = json.loads((release / 'prompt-labels.json').read_text())
    wavs = [name for name in checksums if name.endswith('.wav')]
    evidence = root / 'evidence.txt'
    evidence.write_text('evidence\n')
    return dict(
        schema_version='musa-reference-inventory-1',
        audit_id='automatic-reference-audit-v1', task='TASK-040',
        roadmap='RM-004', issue=88, created='2026-11-10', state='audited',
        scope=dict(automatic_only=True, human_listening=False,
                   new_acquisition=False, new_rendering=False,
                   new_inference=False, new_listener_collection=False,
                   performed=['test'], not_performed=['test']),
        release_binding=dict(
            package_path=str(release.relative_to(root)),
            checksums_path=str((release / 'checksums.json').relative_to(root)),
            checksums_sha256=digest(release / 'checksums.json'),
            files=len(checksums),
            bytes=sum((release / name).stat().st_size for name in checksums),
            tree_files_including_checksums=sum(1 for p in release.rglob('*') if p.is_file()),
            tree_bytes_including_checksums=sum(p.stat().st_size for p in release.rglob('*') if p.is_file()),
            attempts=len(report['attempts']), states=report['states'],
            wav_files=len(wavs),
            wav_bytes=sum((release / name).stat().st_size for name in wavs),
            report_sha256=digest(release / 'report.json'),
            prompt_labels_sha256=digest(release / 'prompt-labels.json'),
            verifier='test verifier',
            verification_receipt='release/release-verification.json',
            verified=True, inference_free_replay=True,
            original_bytes_preserved=True, measured_runtime_seconds=1.0),
        field_verifiability=[field(name) for name in
                             ('file_integrity', 'duration_seconds',
                              'tempo_bpm_constructed', 'tempo_bpm_annotated',
                              'instrument_identity', 'musical_role',
                              'perceived_timbre', 'technical_usability')],
        sources=[source('local-source'), source('remote-source', status='not_acquired',
                                                 disposition='not_acquired_pending_decision',
                                                 path='', acquisition=True)],
        controls=[dict(id='control', kind='deterministic_control', title='test',
                       status='proposed_not_rendered', resource_set='timing-controls',
                       construction=dict(x=1),
                       fields=dict(duration_seconds='supported'),
                       acquisition_required=False,
                       license_dependency='none',
                       claim_scope=dict(physical_or_construction=['test fact'],
                                        perceptual='not_established',
                                        statement='Physical/construction facts only; no perceptual claim.'),
                       limitations=['Physical/construction truth only; no perceptual claim is established.'])],
        instrument_identity_vs_function=dict(
            statement='A MIDI program does not establish perceived role.',
            midi_program_establishes=['program'], midi_program_does_not_establish=['role'],
            fields_establishable_without_listening=['duration_seconds'],
            fields_not_establishable_without_listening=['musical_role'],
            consequence='role unsupported'),
        acceptance_coverage=[
            dict(id=f'AC{i}', criterion=f'criterion {i}', status='met',
                 evidence=['test']) for i in (1, 2, 3)],
        unsupported_fields=[dict(field=name, status='unsupported', reason='test',
                                 consequence='test') for name in
                            ('musical_role', 'perceived_timbre', 'key',
                             'generated_domain_musical_accuracy')],
        decisions_needed=[decision(i) for i in range(1, 9)],
        local_evidence=[dict(id='evidence', path='evidence.txt',
                             bytes=evidence.stat().st_size,
                             sha256=digest(evidence), role='test')],
        verification=dict(verifier='scripts/verify_reference_inventory.py'),
    )


def build_release(root: Path) -> Path:
    release = root / 'release'
    release.mkdir()
    (release / 'audio.wav').write_bytes(b'RIFFtest')
    write_json(release / 'report.json', dict(attempts=[dict(id='a')],
                                             states={'usable': 1}))
    write_json(release / 'prompt-labels.json', [dict(attempt_id='a')])
    checksums = {name: digest(release / name) for name in
                 ('audio.wav', 'report.json', 'prompt-labels.json')}
    write_json(release / 'checksums.json', checksums)
    write_json(release / 'release-verification.json', dict(
        exit_code=0,
        verifier_output=dict(verified=True, attempts=1, files=len(checksums),
                             bytes=sum((release / name).stat().st_size for name in checksums),
                             inference_free_replay=True),
        release=dict(checksums_sha256_before=digest(release / 'checksums.json'),
                     checksums_sha256_after=digest(release / 'checksums.json'))))
    return release


def fixture(tmp_path, monkeypatch):
    release = build_release(tmp_path)
    inventory = build_inventory(tmp_path, release)
    (tmp_path / 'data').mkdir()
    (tmp_path / 'data/source').write_text('source\n')
    estimates = json.loads((ARTIFACTS / 'resource-estimates.json').read_text())
    artifacts = tmp_path / 'artifacts'
    artifacts.mkdir()
    write_json(artifacts / 'inventory.json', inventory)
    write_json(artifacts / 'resource-estimates.json', estimates)
    monkeypatch.setattr(verifier, 'ROOT', tmp_path)
    return inventory, estimates, release


def test_committed_inventory_and_estimates_are_complete():
    inventory = json.loads((ARTIFACTS / 'inventory.json').read_text())
    estimates = json.loads((ARTIFACTS / 'resource-estimates.json').read_text())
    assert inventory['task'] == 'TASK-040'
    assert inventory['issue'] == 88
    assert len(inventory['acceptance_coverage']) == 3
    assert {row['id'] for row in inventory['acceptance_coverage']} == {'AC1', 'AC2', 'AC3'}
    assert all(row['status'] == 'met' for row in inventory['acceptance_coverage'])
    assert len(inventory['decisions_needed']) == 10
    assert len(inventory['sources']) == 17
    assert len(inventory['controls']) == 7
    assert len(inventory['field_verifiability']) == 21
    assert {row['field'] for row in inventory['unsupported_fields']} >= {
        'musical_role', 'perceived_timbre', 'key', 'generated_domain_musical_accuracy'}
    assert estimates['totals']['new_control_clips'] == 240
    assert estimates['totals']['total_evaluated_clips'] == 432
    assert estimates['totals']['storage_budget_bytes'] >= estimates['totals']['total_new_storage_bytes_with_fluidsynth']
    assert estimates['totals']['new_acquisition_recommended'] is False
    assert estimates['budget']['gpu_required'] is False


def test_verifier_accepts_valid_fixture(tmp_path, monkeypatch):
    inventory, estimates, release = fixture(tmp_path, monkeypatch)
    counts = verifier.verify_inventory(inventory)
    assert counts['source_count'] == 2
    release_counts = verifier.verify_release(inventory, release, full=True)
    assert release_counts['attempts'] == 1
    estimate_counts = verifier.verify_estimates(estimates, inventory)
    assert estimate_counts['new_control_clips'] == 240
    clean = tmp_path / 'artifacts'
    (clean / 'note.json').write_text('{}\n')
    assert verifier.check_artifact_tree(clean)['files'] >= 1


def test_verifier_rejects_unavailable_source_treated_as_acquired(tmp_path, monkeypatch):
    inventory, _, _ = fixture(tmp_path, monkeypatch)
    inventory['sources'][1]['disposition'] = 'eligible_as_evaluated_material_only'
    with pytest.raises(ValueError, match='treated as acquired'):
        verifier.verify_inventory(inventory)


def test_verifier_rejects_missing_acceptance_criterion(tmp_path, monkeypatch):
    inventory, _, _ = fixture(tmp_path, monkeypatch)
    inventory['acceptance_coverage'].pop()
    with pytest.raises(ValueError, match='three TASK-040 criteria'):
        verifier.verify_inventory(inventory)


def test_verifier_rejects_missing_decision_default(tmp_path, monkeypatch):
    inventory, _, _ = fixture(tmp_path, monkeypatch)
    inventory['decisions_needed'][0]['default_if_unresolved'] = ''
    with pytest.raises(ValueError, match='lacks default'):
        verifier.verify_inventory(inventory)


def test_verifier_rejects_estimate_total_mismatch(tmp_path, monkeypatch):
    inventory, estimates, _ = fixture(tmp_path, monkeypatch)
    estimates['totals']['new_control_storage_bytes'] += 1
    with pytest.raises(ValueError, match='new_control_storage_bytes'):
        verifier.verify_estimates(estimates, inventory)


def test_verifier_rejects_release_hash_mismatch(tmp_path, monkeypatch):
    inventory, _, release = fixture(tmp_path, monkeypatch)
    original = (release / 'report.json').read_bytes()
    (release / 'report.json').write_bytes(b' ' * len(original))
    with pytest.raises(ValueError, match='report hash mismatch'):
        verifier.verify_release(inventory, release, full=False)


def test_default_verifier_is_read_only(tmp_path, monkeypatch):
    inventory, _, release = fixture(tmp_path, monkeypatch)
    argv = ['verify_reference_inventory',
            '--inventory', str(tmp_path / 'artifacts/inventory.json'),
            '--resource-estimates', str(tmp_path / 'artifacts/resource-estimates.json'),
            '--release-package', str(release)]
    monkeypatch.setattr(verifier.sys, 'argv', argv)
    assert verifier.main() == 0
    assert not (tmp_path / 'receipt.json').exists()
    assert not (tmp_path / 'checksums.json').exists()


def test_explicit_receipt_records_actual_mode(tmp_path, monkeypatch):
    inventory, _, release = fixture(tmp_path, monkeypatch)
    receipt = tmp_path / 'artifacts/receipt.json'
    checksums = tmp_path / 'artifacts/checksums.json'
    argv = ['verify_reference_inventory',
            '--inventory', str(tmp_path / 'artifacts/inventory.json'),
            '--resource-estimates', str(tmp_path / 'artifacts/resource-estimates.json'),
            '--release-package', str(release),
            '--receipt', str(receipt), '--checksums', str(checksums)]
    monkeypatch.setattr(verifier.sys, 'argv', argv)
    assert verifier.main() == 0
    payload = json.loads(receipt.read_text())
    assert payload['mode'] == 'fast'
    assert payload['read_only'] is False
    assert '--full-release' not in payload['command']
    assert json.loads(checksums.read_text())['receipt.json'] == digest(receipt)


def test_explicit_full_receipt_records_full_mode(tmp_path, monkeypatch):
    inventory, _, release = fixture(tmp_path, monkeypatch)
    receipt = tmp_path / 'artifacts/receipt.json'
    argv = ['verify_reference_inventory',
            '--inventory', str(tmp_path / 'artifacts/inventory.json'),
            '--resource-estimates', str(tmp_path / 'artifacts/resource-estimates.json'),
            '--release-package', str(release),
            '--full-release', '--receipt', str(receipt)]
    monkeypatch.setattr(verifier.sys, 'argv', argv)
    assert verifier.main() == 0
    payload = json.loads(receipt.read_text())
    assert payload['mode'] == 'full'
    assert payload['read_only'] is False
    assert '--full-release' in payload['command']


def test_verifier_rejects_missing_claim_scope(tmp_path, monkeypatch):
    inventory, _, _ = fixture(tmp_path, monkeypatch)
    inventory['sources'][0].pop('claim_scope')
    with pytest.raises(ValueError, match='claim_scope'):
        verifier.verify_inventory(inventory)


def test_verifier_rejects_perceptual_claim_support(tmp_path, monkeypatch):
    inventory, _, _ = fixture(tmp_path, monkeypatch)
    inventory['field_verifiability'][0]['perceptual_claim_supported'] = True
    with pytest.raises(ValueError, match='must not claim perceptual support'):
        verifier.verify_inventory(inventory)


def test_verifier_rejects_limitation_without_scope(tmp_path, monkeypatch):
    inventory, _, _ = fixture(tmp_path, monkeypatch)
    inventory['sources'][0]['limitations'] = ['test limitation']
    with pytest.raises(ValueError, match='limitations must distinguish'):
        verifier.verify_inventory(inventory)


def test_artifact_tree_rejects_audio(tmp_path, monkeypatch):
    monkeypatch.setattr(verifier, 'ROOT', tmp_path)
    clean = tmp_path / 'clean'
    clean.mkdir()
    (clean / 'inventory.json').write_text('{}\n')
    assert verifier.check_artifact_tree(clean)['files'] == 1
    (clean / 'audio.wav').write_bytes(b'RIFF')
    with pytest.raises(ValueError, match='audio files'):
        verifier.check_artifact_tree(clean)
