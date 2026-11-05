#!/usr/bin/env python3
"""Export a small CLAP validation bundle, or verify its portable CPU query encoder."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gc
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.retrieval.clap import (
    CHECKPOINT_NAME, ClapEncoder, PROMPTS, compare_vectors, prepare_waveform,
    read_audio, require_settings, select_proxy, settings, unit_vectors,
)
from musa.retrieval.contracts import (
    FileReference, Manifest, adapt_audited_catalogs, audit_fingerprints,
    configuration_hash, file_hash, resolve_path, validate_artifact, write_table,
)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def gpu_readiness():
    """Require both workstation GPUs and actual CUDA allocations on each."""
    import torch
    result = subprocess.run(['nvidia-smi', '--query-gpu=name,uuid,driver_version', '--format=csv,noheader'],
                            check=True, capture_output=True, text=True)
    devices = result.stdout.strip().splitlines()
    if len(devices) != 2 or not all('RTX A6000' in row for row in devices) or torch.cuda.device_count() != 2:
        raise ValueError('expected two enumerated RTX A6000 GPUs')
    for index in range(2):
        value = torch.ones(16, device=f'cuda:{index}')
        if value.sum().item() != 16:
            raise ValueError('CUDA allocation/computation test failed')
        torch.cuda.synchronize(index)
    return dict(devices=devices, allocation_on_both=True)


def export_bundle(checkpoint: Path, output: Path, audit: Path, audio_root: Path, device: str):
    if output.exists():
        raise ValueError('output already exists; use a fresh directory per run')
    # Readiness failure occurs before constructing the model or creating artifacts.
    readiness = gpu_readiness() if device.startswith('cuda') else None
    samples, selection = select_proxy(adapt_audited_catalogs(audit), audio_root)
    encoder = ClapEncoder(checkpoint, device=device)
    environment = encoder.metadata()
    text = encoder.text(PROMPTS)
    audio = []
    for row in selection:
        decoded, rate, _ = read_audio(resolve_path(audio_root, row['path']), row['audio_sha256'])
        audio.append(encoder.audio(prepare_waveform(decoded, rate)))
    matrix = unit_vectors(np.concatenate(audio), rows=len(samples))
    audio_repeat = []
    for row in selection:
        decoded, rate, _ = read_audio(resolve_path(audio_root, row['path']), row['audio_sha256'])
        audio_repeat.append(encoder.audio(prepare_waveform(decoded, rate)))
    repeat = dict(audio=compare_vectors(matrix, np.concatenate(audio_repeat)),
                  text=compare_vectors(text, encoder.text(PROMPTS)))
    fingerprint = encoder.tokenizer_fingerprint
    del encoder
    gc.collect()
    cpu = ClapEncoder(checkpoint, device='cpu')
    cpu_environment = cpu.metadata()
    cpu_text = cpu.text(PROMPTS)
    agreement = compare_vectors(text, cpu_text)
    if fingerprint != cpu.tokenizer_fingerprint:
        raise ValueError('CPU/GPU tokenizer fingerprint mismatch')
    if not agreement['passed'] or not all(check['passed'] for check in repeat.values()):
        raise ValueError(f'CLAP repeatability or CPU compatibility failed: {repeat}, {agreement}')
    output.mkdir(parents=True)
    write_json(output/'selection.json', dict(policy='first canonical ID per role/duration; authoritative input order',
               rows=selection, audit_inputs=[item.model_dump() for item in audit_fingerprints(audit)]))
    write_table(samples, output/'samples.parquet')
    config = settings()
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if subprocess.check_output(['git', 'status', '--porcelain'], text=True).strip():
        revision += '+working-tree'
    common = dict(sample_ids=[s.sample_id for s in samples], audio_sha256=[s.audio_sha256 for s in samples],
                  extraction_configuration=config, configuration_sha256=configuration_hash(config),
                  producer='musa-clap-validation', code_version=revision, preprocessing=config['preprocessing'])
    sample_manifest = Manifest(kind='samples', output=FileReference(path='samples.parquet', sha256=file_hash(output/'samples.parquet')),
        inputs=[FileReference(path='selection.json', sha256=file_hash(output/'selection.json'))], shape=[len(samples)], **common)
    (output/'samples.manifest.json').write_text(sample_manifest.model_dump_json(indent=2)+'\n')
    np.save(output/'audio.npy', matrix, allow_pickle=False)
    manifest = Manifest(kind='embeddings', output=FileReference(path='audio.npy', sha256=file_hash(output/'audio.npy')),
        inputs=[FileReference(path=name, sha256=file_hash(output/name)) for name in ('samples.parquet','samples.manifest.json')],
        shape=list(matrix.shape), dtype=str(matrix.dtype), model_identifier=CHECKPOINT_NAME, **common)
    (output/'audio.manifest.json').write_text(manifest.model_dump_json(indent=2)+'\n')
    report = dict(schema_version='clap-validation-1', created_utc=datetime.now(timezone.utc).isoformat(),
        configuration=config, configuration_sha256=configuration_hash(config), code_version=revision,
        producer_source_sha256={name: file_hash(Path(__file__).resolve().parents[1]/name)
                               for name in ('scripts/validate_clap.py', 'src/musa/retrieval/clap.py')},
        environment=environment, cpu_environment=cpu_environment, gpu_readiness=readiness,
        prompts=list(PROMPTS), text_vectors=text.tolist(), cpu_text_vectors=cpu_text.tolist(),
        repeatability=repeat, cpu_agreement=agreement,
        checks=dict(audio_shape=list(matrix.shape), text_shape=list(text.shape),
                    finite=True, l2_norm_atol=1e-5,
                    audio_max_norm_error=float(np.max(np.abs(np.linalg.norm(matrix, axis=1)-1))),
                    text_max_norm_error=float(np.max(np.abs(np.linalg.norm(text, axis=1)-1)))),
        acceptance='passed' if readiness else 'pending_gpu',
        files=[dict(path=name, sha256=file_hash(output/name)) for name in
               ('selection.json','samples.parquet','samples.manifest.json','audio.npy','audio.manifest.json')])
    write_json(output/'validation.json', report)
    load_bundle(output)  # verify the saved portable envelope, not only in-memory results
    return report


def load_bundle(root: Path):
    """Reject incompatible configuration and damaged or misaligned artifacts."""
    report = json.loads((root/'validation.json').read_text())
    if report['schema_version'] != 'clap-validation-1':
        raise ValueError('incompatible validation report version')
    require_settings(report['configuration'])
    if report['configuration_sha256'] != configuration_hash(report['configuration']):
        raise ValueError('report configuration hash mismatch')
    expected = {'selection.json','samples.parquet','samples.manifest.json','audio.npy','audio.manifest.json'}
    references = [FileReference.model_validate(item) for item in report['files']]
    if len(references) != len(expected) or {item.path for item in references} != expected:
        raise ValueError('missing or duplicate bundle fingerprints')
    for item in references:
        item.verify(root)
    samples_manifest = Manifest.model_validate_json((root/'samples.manifest.json').read_text())
    samples = validate_artifact(samples_manifest, root)
    manifest = Manifest.model_validate_json((root/'audio.manifest.json').read_text())
    require_settings(manifest.extraction_configuration)
    require_settings(samples_manifest.extraction_configuration)
    if manifest.preprocessing != settings()['preprocessing'] or manifest.model_identifier != CHECKPOINT_NAME:
        raise ValueError('manifest encoder compatibility mismatch')
    if manifest.kind != 'embeddings' or samples_manifest.kind != 'samples' or manifest.failures:
        raise ValueError('smoke bundle requires successful samples and embeddings')
    matrix = validate_artifact(manifest, root, samples=samples)
    unit_vectors(matrix, rows=len(samples))
    selection = json.loads((root/'selection.json').read_text())['rows']
    if [(row['sample_id'], row['audio_sha256']) for row in selection] != [(s.sample_id, s.audio_sha256) for s in samples]:
        raise ValueError('selection identity alignment mismatch')
    if report['prompts'] != list(PROMPTS):
        raise ValueError('incompatible validation prompts')
    if report['environment']['tokenizer_fingerprint'] != report['cpu_environment']['tokenizer_fingerprint']:
        raise ValueError('saved tokenizer fingerprints disagree')
    if not all(report['repeatability'][kind]['passed'] for kind in ('audio', 'text')):
        raise ValueError('saved repeatability checks failed')
    text = unit_vectors(np.asarray(report['text_vectors'], dtype=np.float32), rows=len(PROMPTS))
    cpu_text = unit_vectors(np.asarray(report['cpu_text_vectors'], dtype=np.float32), rows=len(PROMPTS))
    if not compare_vectors(text, cpu_text)['passed']:
        raise ValueError('saved CPU agreement failed')
    if report['acceptance'] not in ('passed', 'pending_gpu'):
        raise ValueError('invalid acceptance state')
    if report['acceptance'] == 'passed' and not (report['gpu_readiness'] and report['gpu_readiness']['allocation_on_both']):
        raise ValueError('GPU acceptance lacks readiness evidence')
    return report, samples, matrix, text


def verify_cpu(checkpoint: Path, root: Path):
    report, _, _, reference = load_bundle(root)
    encoder = ClapEncoder(checkpoint, device='cpu', configuration=report['configuration'])
    if encoder.tokenizer_fingerprint != report['environment']['tokenizer_fingerprint']:
        raise ValueError('incompatible tokenizer fingerprint')
    values = encoder.text(report['prompts'])
    agreement = compare_vectors(reference, values)
    if not agreement['passed']:
        raise ValueError(f'CPU query incompatibility: {agreement}')
    result = dict(schema_version='clap-cpu-compatibility-1', report_sha256=file_hash(root/'validation.json'),
                  environment=encoder.metadata(), agreement=agreement)
    return result


def compare_bundles(first: Path, second: Path):
    left, left_samples, left_audio, left_text = load_bundle(first)
    right, right_samples, right_audio, right_text = load_bundle(second)
    if [(s.sample_id, s.audio_sha256) for s in left_samples] != [(s.sample_id, s.audio_sha256) for s in right_samples]:
        raise ValueError('repeat bundles have different sample identities/order')
    if left['environment']['tokenizer_fingerprint'] != right['environment']['tokenizer_fingerprint']:
        raise ValueError('repeat bundles have different tokenizer fingerprints')
    result = dict(schema_version='clap-repeat-1', audio=compare_vectors(left_audio, right_audio),
                  text=compare_vectors(left_text, right_text))
    if not result['audio']['passed'] or not result['text']['passed']:
        raise ValueError(f'independent runs disagree: {result}')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', type=Path)
    parser.add_argument('--output-dir', type=Path, default=Path('data/processed/clap_validation'))
    parser.add_argument('--audit-root', type=Path, default=Path('data/processed/fsld_audit'))
    parser.add_argument('--audio-root', type=Path, default=Path('.'))
    parser.add_argument('--device', default='cuda:0', choices=['cuda:0','cuda:1','cpu'])
    parser.add_argument('--verify-cpu', type=Path, metavar='BUNDLE')
    parser.add_argument('--compare-bundles', type=Path, nargs=2, metavar=('FIRST', 'SECOND'))
    args = parser.parse_args()
    try:
        if args.compare_bundles:
            result = compare_bundles(*args.compare_bundles)
        elif args.checkpoint is None:
            parser.error('--checkpoint is required for inference')
        elif args.verify_cpu:
            result = verify_cpu(args.checkpoint, args.verify_cpu)
        else:
            result = export_bundle(args.checkpoint, args.output_dir, args.audit_root, args.audio_root, args.device)
        print(json.dumps({key: result[key] for key in ('schema_version','acceptance','agreement','repeatability','cpu_agreement','audio','text') if key in result}))
    except (ValueError, RuntimeError, OSError, KeyError, ImportError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'CLAP validation failed: {exc}\n')


if __name__ == '__main__':
    main()
