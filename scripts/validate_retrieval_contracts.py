#!/usr/bin/env python3
"""Validate local audited catalogs and export a portable v1 sample artifact."""
import argparse
from collections import Counter
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.retrieval.contracts import (
    Descriptors, Manifest, Query, Response, adapt_audited_catalogs, audit_fingerprints,
    configuration_hash, file_hash, validate_artifact, verify_sample_audio, write_table,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit-root',type=Path,default=Path('data/processed/fsld_audit'))
    parser.add_argument('--output-dir',type=Path,default=Path('data/processed/retrieval_contracts'))
    parser.add_argument('--audio-root',type=Path,default=Path('.'))
    args=parser.parse_args()
    audit=args.audit_root.resolve();output=args.output_dir.resolve()
    if output == audit or output.is_relative_to(audit) or audit.is_relative_to(output):
        parser.error('output must be separate from audit inputs')
    samples=adapt_audited_catalogs(audit)
    verify_sample_audio(samples,args.audio_root)
    output.mkdir(parents=True,exist_ok=True)
    write_table(samples,output/'samples.parquet')
    config={'identity':'fsld:<sound_id>','adapter':'audited-catalog-v1'}
    revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    manifest=Manifest(kind='samples',output=dict(path='samples.parquet',sha256=file_hash(output/'samples.parquet')),
        inputs=audit_fingerprints(audit),sample_ids=[s.sample_id for s in samples],audio_sha256=[s.audio_sha256 for s in samples],
        extraction_configuration=config,configuration_sha256=configuration_hash(config),producer='musa-'+version('musa'),
        code_version=revision+'+working-tree',preprocessing={'audio':'unchanged'},shape=[len(samples)])
    (output/'samples.manifest.json').write_text(manifest.model_dump_json(indent=2)+'\n')
    restored=validate_artifact(Manifest.model_validate_json((output/'samples.manifest.json').read_text()),output,input_root=audit)
    assert restored==samples
    for model in (Query,Response,Manifest,Descriptors):
        (output/(model.__name__.lower()+'.schema.json')).write_text(json.dumps(model.model_json_schema(),indent=2)+'\n')
    memberships=Counter(m.catalog for s in samples for m in s.memberships)
    shared=[s for s in samples if len(s.memberships)==2]
    summary=dict(samples=len(samples),memberships=dict(memberships),shared_sources=len(shared),
        differing_roles=sum(s.memberships[0].role!=s.memberships[1].role for s in shared),
        duplicate_audio_groups=sum(n>1 for n in Counter(s.audio_sha256 for s in samples).values()),
        audio_copies_verified=sum(memberships.values()),table_sha256=manifest.output.sha256)
    (output/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,sort_keys=True))


if __name__=='__main__':
    main()
