"""Manifest integrity and explicit alignment validation. No positional joins."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
import pandas as pd
from pydantic import Field, field_validator, model_validator

from .models import (Contract, Count, Descriptors, Nonblank, RelativePath, Sample,
                     SampleID, Sha256, resolve_path)


def file_hash(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def configuration_hash(configuration: dict) -> str:
    try:
        encoded = json.dumps(configuration, sort_keys=True, separators=(',', ':'), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError('configuration must contain finite JSON values') from exc
    return hashlib.sha256(encoded.encode()).hexdigest()


class FileReference(Contract):
    path: RelativePath
    sha256: Sha256

    def verify(self, root: Path) -> Path:
        path = resolve_path(root, self.path)
        if file_hash(path) != self.sha256:
            raise ValueError(f'hash mismatch: {self.path}')
        return path


class Failure(Contract):
    sample_id: SampleID
    audio_sha256: Sha256
    reason: Nonblank


class Manifest(Contract):
    schema_version: Literal['1.0.0'] = '1.0.0'
    kind: Literal['samples','descriptors','embeddings']
    output: FileReference
    inputs: list[FileReference] = Field(min_length=1)
    sample_ids: list[SampleID]
    audio_sha256: list[Sha256]
    extraction_configuration: dict
    configuration_sha256: Sha256
    producer: Nonblank
    code_version: Nonblank
    preprocessing: dict
    model_identifier: Nonblank | None = None
    shape: list[Count]
    dtype: Nonblank | None = None
    failures: list[Failure] = Field(default_factory=list)

    @field_validator('extraction_configuration', 'preprocessing')
    @classmethod
    def json_configuration(cls, value):
        configuration_hash(value)  # reject nonfinite or non-JSON configuration values
        return value

    @model_validator(mode='after')
    def structure(self):
        if self.configuration_sha256 != configuration_hash(self.extraction_configuration):
            raise ValueError('configuration hash mismatch')
        if len(self.sample_ids) != len(self.audio_sha256) or len(set(self.sample_ids)) != len(self.sample_ids):
            raise ValueError('duplicate or misaligned IDs/hashes')
        failure_ids = [f.sample_id for f in self.failures]
        if len(set(failure_ids)) != len(failure_ids) or set(failure_ids) & set(self.sample_ids):
            raise ValueError('duplicate/overlapping failures')
        suffix = '.npy' if self.kind == 'embeddings' else '.parquet'
        if not self.output.path.endswith(suffix):
            raise ValueError(f'expected {suffix} output')
        if not self.shape or self.shape[0] != len(self.sample_ids):
            raise ValueError('row count mismatch')
        if self.kind == 'embeddings':
            if len(self.shape) != 2 or self.shape[1] <= 0 or not self.dtype or not self.model_identifier:
                raise ValueError('embeddings require dimensions, dtype and model identifier')
            try:
                dtype = np.dtype(self.dtype)
            except TypeError as exc:
                raise ValueError('invalid matrix dtype') from exc
            if dtype.kind != 'f':
                raise ValueError('embedding dtype must be floating point')
        elif self.failures or self.dtype is not None or len(self.shape) != 1:
            raise ValueError('tables use row shape and explicit nullable descriptor failures')
        return self


def validate_artifact(manifest: Manifest, root: Path, *, samples: list[Sample] | None = None,
                      input_root: Path | None = None):
    """Verify declared files and content. Derived artifacts require authoritative samples.

    roots are caller supplied; all input fingerprints are verified, not just outputs.
    Successful embedding rows retain input order with failed rows removed.
    """
    for reference in manifest.inputs:
        reference.verify(input_root if input_root is not None else root)
    path = manifest.output.verify(root)
    if manifest.kind != 'samples' and samples is None:
        raise ValueError('authoritative input samples required')
    if samples is not None:
        input_ids = [s.sample_id for s in samples]
        if len(set(input_ids)) != len(input_ids):
            raise ValueError('duplicate authoritative IDs')
        expected = dict(zip(input_ids, [s.audio_sha256 for s in samples]))
        failures = {f.sample_id: f.audio_sha256 for f in manifest.failures}
        if set(manifest.sample_ids) | set(failures) != set(input_ids):
            raise ValueError('unaccounted or unexpected samples')
        if manifest.sample_ids != [sid for sid in input_ids if sid not in failures]:
            raise ValueError('reordered sample IDs')
        if any(expected[sid] != sha for sid,sha in list(zip(manifest.sample_ids,manifest.audio_sha256))+list(failures.items())):
            raise ValueError('audio hashes do not match input samples')
    if manifest.kind == 'embeddings':
        matrix = np.load(path, allow_pickle=False)
        if list(matrix.shape) != manifest.shape or matrix.dtype != np.dtype(manifest.dtype) or not np.isfinite(matrix).all():
            raise ValueError('matrix shape, dtype or finite-value mismatch')
        return matrix
    frame = pd.read_parquet(path)
    if len(frame) != manifest.shape[0]:
        raise ValueError('table length mismatch')
    model = Sample if manifest.kind == 'samples' else Descriptors
    # Nested contracts are stored as JSON strings in Parquet, scalar IDs/hashes as columns.
    if list(frame.columns) != ['sample_id','audio_sha256','record_json']:
        raise ValueError('invalid table columns')
    if frame.sample_id.tolist() != manifest.sample_ids or frame.audio_sha256.tolist() != manifest.audio_sha256:
        raise ValueError('table IDs/hashes do not match manifest order')
    records = [model.model_validate_json(value) for value in frame.record_json]
    if [r.sample_id for r in records] != manifest.sample_ids or [r.audio_sha256 for r in records] != manifest.audio_sha256:
        raise ValueError('nested records do not match table identity')
    return records


def write_table(records: list[Sample] | list[Descriptors], path: Path) -> None:
    """Write the v1 Parquet envelope; caller creates/hashes the manifest afterward."""
    pd.DataFrame([{'sample_id': r.sample_id, 'audio_sha256': r.audio_sha256,
                   'record_json': r.model_dump_json()} for r in records],
                 columns=['sample_id','audio_sha256','record_json']).to_parquet(path,index=False)


def verify_sample_audio(samples: list[Sample], root: Path) -> None:
    """Verify every catalog audio copy against the audited hash under a supplied root."""
    for sample in samples:
        for membership in sample.memberships:
            path = resolve_path(root, membership.audio_path)
            if file_hash(path) != sample.audio_sha256:
                raise ValueError(f'audio hash mismatch: {membership.audio_path}')
