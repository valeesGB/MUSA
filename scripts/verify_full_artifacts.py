#!/usr/bin/env python3
"""Copy and validate full extraction artifacts independently of their cache."""
import argparse
import json
from pathlib import Path
import shutil
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.retrieval.contracts import Manifest, configuration_hash, file_hash, validate_artifact
from musa.retrieval.dense import load_embeddings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-root', type=Path, required=True)
    parser.add_argument('--sample-root', type=Path, required=True)
    parser.add_argument('--audit-root', type=Path, required=True)
    args = parser.parse_args()
    root = args.run_root
    samples = validate_artifact(Manifest.model_validate_json((args.sample_root/'samples.manifest.json').read_text()),
                                args.sample_root, input_root=args.audit_root)
    samples = [s for s in samples if any(m.catalog == 'full' for m in s.memberships)]
    copied = root/'imported'
    if copied.exists():
        raise ValueError('use a fresh imported directory')
    shutil.copytree(root/'dense', copied/'dense', ignore=shutil.ignore_patterns('cache'))
    shutil.copytree(root/'acoustics', copied/'acoustics')
    shutil.copytree(args.sample_root, copied/'retrieval_contracts')
    dense_samples, embedding, matrix, metadata = load_embeddings(copied/'dense')
    if [s.model_dump(mode='json') for s in samples] != [s.model_dump(mode='json') for s in dense_samples]:
        raise ValueError('full sample identities differ')
    descriptor = Manifest.model_validate_json((copied/'acoustics/descriptors.manifest.json').read_text())
    rows = validate_artifact(descriptor, copied/'acoustics', samples=samples,
                             input_root=copied/'retrieval_contracts')
    scaling = json.loads(Path('docs/experiments/artifacts/proxy-evaluation-v1/scaling.json').read_text())
    comparisons = dict(descriptor_configuration_unchanged=descriptor.extraction_configuration == scaling['descriptor_configuration'],
                       encoder_configuration_unchanged=embedding.extraction_configuration == scaling['encoder_configuration'])
    if not all(comparisons.values()):
        raise ValueError('extraction settings differ from proxy freeze')
    files = {}
    for directory in ('dense','acoustics','retrieval_contracts'):
        for path in sorted((copied/directory).iterdir()):
            if path.is_file():
                files[path.relative_to(copied).as_posix()] = file_hash(path)
    report = dict(schema_version='1.0.0', full_samples=len(samples), descriptor_rows=len(rows),
        embedding_shape=list(matrix.shape), embedding_dtype=str(matrix.dtype),
        embedding_failures=[f.model_dump(mode='json') for f in embedding.failures],
        descriptor_failures={field: [r.sample_id for r in rows if getattr(r,field).value is None]
                             for field in ('estimated_bpm','chroma','lfer','spectral_centroid_hz','rms_mean')},
        descriptor_configuration_sha256=descriptor.configuration_sha256,
        encoder_configuration_sha256=embedding.configuration_sha256,
        copied_bundle_cache_present=(copied/'dense/cache').exists(), copied_files_sha256=files,
        ordered_id_hash_sha256=configuration_hash([dict(id=s.sample_id,sha256=s.audio_sha256) for s in samples]),
        imported_validation_passed=True, **comparisons)
    (root/'artifact-verification.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
