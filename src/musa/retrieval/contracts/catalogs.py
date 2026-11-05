"""Adapter from corrected FSLD catalogs and audit provenance, without relabeling."""
import json
from pathlib import Path

import pandas as pd

from .artifacts import FileReference, file_hash
from .models import Membership, Provenance, Sample, resolve_path


def adapt_audited_catalogs(audit_root: Path) -> list[Sample]:
    """Require traceable audit identities and aligned corrected values.

    Audio integrity is retained from the completed audit, not remeasured here.
    Use artifact validation with caller roots to verify subsequent transfers.
    """
    crosswalk = pd.read_parquet(audit_root/'identity_crosswalk.parquet')
    provenance = pd.read_parquet(audit_root/'field_provenance.parquet')
    if set(crosswalk.catalog) != {'proxy', 'full'} or set(provenance.catalog) != {'proxy', 'full'}:
        raise ValueError('unexpected or missing audit catalogs')
    samples = {}
    for catalog in ('proxy','full'):
        frame = pd.read_parquet(audit_root/f'fsld_{catalog}_catalog.corrected.parquet')
        identities = crosswalk[crosswalk.catalog == catalog]
        fields = provenance[provenance.catalog == catalog]
        if identities.row.tolist() != list(range(len(frame))) or len(fields) != len(frame)*3:
            raise ValueError('catalog/audit row mismatch')
        field_map = {}
        for provenance_row, record in zip(fields.index, fields.to_dict('records')):
            record['_provenance_row'] = int(provenance_row)
            k = (record['row'],record['field'])
            if k in field_map:
                raise ValueError('duplicate field provenance')
            field_map[k] = record
        for i,(row,identity) in enumerate(zip(frame.to_dict('records'),identities.to_dict('records'))):
            if identity['traceable'] is not True or identity['sample_id'] != row['sample_id'] or identity['file_path'] != row['file_path']:
                raise ValueError('untraceable or mismatched catalog identity')
            sid = identity['source_sound_id']
            if type(sid) is not int or sid <= 0:
                raise ValueError('invalid audit source ID')
            labels = {}
            values = {}
            for field,column in (('role','role'),('bpm','bpm_gt'),('key','key_gt')):
                p = field_map[(i,field)]
                value = None if pd.isna(row[column]) else row[column]
                if p['sample_id'] != row['sample_id'] or p['source_sound_id'] != sid or (json.loads(p['corrected_value']) != value and not (value is None and json.loads(p['corrected_value']) == 'nan')):
                    raise ValueError('catalog label/provenance mismatch')
                values[field] = value
                labels[field] = Provenance(source=p['role_origin'] if field == 'role' else 'annotation_consolidation',
                    reference='field_provenance.parquet', row=p['_provenance_row'],
                    transformation=p['transformation'], evaluation_eligible=p['eligible'],
                    exclusion_reasons=json.loads(p['exclusion_reasons_json']), policy_version=p['policy_version'])
            membership = Membership(sample_id=f'fsld:{sid}',catalog=catalog,row=i,legacy_id=row['sample_id'],audio_path=row['file_path'],
                                    text_tags=row['text_tags'],labels=labels,**values)
            canonical = f'fsld:{sid}'
            if canonical in samples:
                sample = samples[canonical]
                if sample.audio_sha256 != identity['sha256']:
                    raise ValueError('shared source audio hash mismatch')
                samples[canonical] = Sample(**{**sample.model_dump(), 'memberships':sample.memberships+[membership]})
            else:
                samples[canonical] = Sample(sample_id=canonical,source_sound_id=sid,audio_sha256=identity['sha256'],memberships=[membership])
    return sorted(samples.values(), key=lambda s:s.sample_id)


def audit_fingerprints(audit_root: Path) -> list[FileReference]:
    """Fingerprints to include in a derived sample manifest (root = audit_root)."""
    names = ['input_manifest.json','identity_crosswalk.parquet','field_provenance.parquet'] + [
        f'fsld_{catalog}_catalog.corrected.parquet' for catalog in ('proxy','full')]
    return [FileReference(path=name,sha256=file_hash(resolve_path(audit_root,name))) for name in names]
