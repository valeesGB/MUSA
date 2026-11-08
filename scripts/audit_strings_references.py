#!/usr/bin/env python3
"""Record actual MedleyDB string-section metadata/access coverage; no inference."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data/raw/medleydb-strings-v3'
REPO = ROOT/'data/raw/medleydb-metadata-v3'
OUT = ROOT/'benchmarks/classifier-feasibility-v3/strings-reference-audit.json'
REV = '537bb7bad0601fc58e4fff8404f71658b86ef60e'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section_stems(metadata):
    result=[]
    for name,stem in metadata.get('stems',{}).items():
        labels=stem.get('instrument')
        labels=labels if isinstance(labels,list) else [labels]
        if 'string section' in labels:
            result.append(dict(id=name,labels=labels,filename=stem['filename'],mixed_stem=len(labels)>1))
    return result


def main():
    actual=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
    if actual!=REV:
        raise ValueError('metadata repository revision differs')
    DATA.mkdir(exist_ok=True)
    tracks={}
    for release in ['v1','v2','extra']:
        name=f'tracklist_{release}.txt'
        path=DATA/name
        if not path.exists():
            r=requests.get(f'https://raw.githubusercontent.com/marl/medleydb/{REV}/medleydb/resources/{name}',timeout=30)
            r.raise_for_status()
            path.write_bytes(r.content)
        # Compare pinned upstream bytes even when an old local copy exists.
        expected=subprocess.check_output(['git','show',f'{REV}:medleydb/resources/{name}'],cwd=REPO)
        if path.read_bytes()!=expected:
            raise ValueError('tracklist bytes differ')
        tracks[release]=set(path.read_text().splitlines())
    files=sorted((REPO/'medleydb/data/Metadata').glob('*.yaml'))
    matches=[]
    for path in files:
        metadata=yaml.safe_load(path.read_text())
        stems=section_stems(metadata)
        if stems:
            track=path.name.removesuffix('_METADATA.yaml')
            release=next((key for key,values in tracks.items() if track in values),'unlisted')
            matches.append(dict(track=track,artist=metadata.get('artist'),release=release,
                has_bleed=metadata.get('has_bleed'),metadata_sha256=sha(path),stems=stems,
                status='candidate metadata only; clip presence/absence not adjudicated'))
    sample=DATA/'MedleyDB_Sample.tar.gz'
    with sample.open('rb') as stream:
        md5=hashlib.file_digest(stream,'md5').hexdigest()
    if md5!='dbb5b4ff5122233915d04cab4486ead1':
        raise ValueError('public sample checksum differs')
    sample_metadata=[]
    with tarfile.open(sample) as archive:
        for member in archive:
            if member.isfile() and member.name.endswith('_METADATA.yaml') and '/._' not in member.name:
                content=archive.extractfile(member).read()
                metadata=yaml.safe_load(content)
                sample_metadata.append(dict(member=member.name,sha256=hashlib.sha256(content).hexdigest(),
                    artist=metadata.get('artist'),string_section_stems=section_stems(metadata)))
    official=[r for r in matches if r['release'] in ['v1','v2']]
    result=dict(state='source and access audit; no classifier validation',metadata_revision=REV,
        audit_script_sha256=sha(Path(__file__)),
        metadata_files=len(files),tracklist_sha256={key:sha(DATA/f'tracklist_{key}.txt') for key in tracks},
        all_string_section_records=matches,
        official_section_recordings=len(official),official_section_artists=len({r['artist'] for r in official}),
        official_release_counts={key:sum(r['release']==key for r in matches) for key in tracks},
        public_sample=dict(source='https://zenodo.org/records/1438309',md5=md5,sha256=sha(sample),
            metadata=sample_metadata,section_recordings=sum(bool(r['string_section_stems']) for r in sample_metadata)),
        access='Public sample acquired; complete v1/v2 audio requires owner access via Zenodo. No access request sent.',
        annotation_limits='Source taxonomy defines string section explicitly. Activity labels are stem-energy-derived and not manually corrected. Track/stem labels are not exhaustive per-clip presence/absence; bleed/mixed stems require review. Extra-collection metadata does not establish audio licensing or access.',
        disposition='insufficient independent recording/artist support for confirmatory strings screening; no solo violin/cello substitution')
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    print('Official string-section recordings/artists:',result['official_section_recordings'],result['official_section_artists'])
    print('Public sample section recordings:',result['public_sample']['section_recordings'])


if __name__=='__main__':
    main()
