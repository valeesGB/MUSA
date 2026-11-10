#!/usr/bin/env python3
"""Reproduce scoring/export and record byte replay and source preservation."""
import argparse
import json
from pathlib import Path

from scripts.report_prompt_coherence import export, outside, score_timbres, write_json
from musa.retrieval.clap import ClapEncoder
from musa.retrieval.contracts import configuration_hash, file_hash


def snapshot(root):
    return {str(p.relative_to(root)):file_hash(p) for p in sorted(root.rglob('*')) if p.is_file()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    inputs=parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--checkpoint',type=Path)
    inputs.add_argument('--timbre-evidence',type=Path,help='Replay saved scores without encoder inference')
    args=parser.parse_args()
    outside(args.bundle,args.output)
    before=snapshot(args.bundle)
    if args.timbre_evidence:
        evidence=json.loads(args.timbre_evidence.read_bytes())
    else:
        encoder=ClapEncoder(args.checkpoint,device='cpu')
        evidence=score_timbres(args.bundle,encoder)
    args.output.mkdir(parents=True,exist_ok=True)
    timbre=args.output/'timbre-evidence.json'
    write_json(timbre,evidence)
    first=export(args.bundle,args.output,timbre)
    hashes={p.name:file_hash(p) for p in (timbre,args.output/'coherence.json',args.output/'coherence.md',args.output/'checksums.json')}
    second=export(args.bundle,args.output,timbre)
    assert first==second
    assert hashes=={name:file_hash(args.output/name) for name in hashes}
    assert before==snapshot(args.bundle)
    write_json(args.output/'verification.json',dict(
        schema_version='musa-prompt-coherence-verification-1',
        source_files=len(before), source_unchanged=True, byte_identical_exports=True,
        attempts=len(first['attempts']), output_sha256=hashes,
        verifier_sha256=file_hash(Path(__file__)), source_snapshot_sha256=configuration_hash(before)))
    print(first['summary'])


if __name__=='__main__':
    main()
