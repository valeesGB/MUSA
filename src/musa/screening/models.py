"""Strict analysis-side prediction contracts; never production labels."""
from typing import Literal
from pydantic import Field, model_validator
from musa.retrieval.contracts.models import (
    Contract, Descriptors, Nonblank, Number, Role, SampleID, Sha256,
)
from musa.retrieval.contracts import configuration_hash

ROLES = ('bass', 'drums', 'keys', 'lead')


class RolePrediction(Contract):
    scores: dict[Role, Number | None]
    score_semantics: Nonblank
    decision: Role | None
    status: Literal['predicted', 'abstained', 'unsupported', 'failed']
    reason: Nonblank | None
    reference_domain_validation_receipt: Nonblank | None = None
    generated_domain_validation_receipt: Nonblank | None = None

    @model_validator(mode='after')
    def consistent(self):
        if set(self.scores) != set(ROLES):
            raise ValueError('exact four-role vocabulary required')
        successful = self.status in ('predicted', 'abstained')
        if any((v is not None) != successful for v in self.scores.values()):
            raise ValueError('successful inference requires scores; failures require nulls')
        if (self.decision is not None) != (self.status == 'predicted'):
            raise ValueError('only predicted status requires a decision')
        if self.status != 'predicted' and self.reason is None:
            raise ValueError('non-predicted status requires reason')
        return self


class Producer(Contract):
    configuration: dict
    configuration_sha256: Sha256
    runtime: dict
    sample_manifest_sha256: Sha256
    descriptor_manifest_sha256: Sha256

    @model_validator(mode='after')
    def integrity(self):
        if configuration_hash(self.configuration) != self.configuration_sha256:
            raise ValueError('producer configuration hash mismatch')
        configuration_hash(self.runtime)
        return self


class KeyEstimate(Contract):
    value: None = None
    status: Literal['unsupported'] = 'unsupported'
    reason: Nonblank = 'No validated key estimator is implemented; chroma is not a key prediction.'
    producer_reference: Nonblank = 'musa-screening/key-unsupported-v1'
    evidence_reference: Nonblank | None = None


class NativeDiagnostics(Contract):
    instrument_scores: dict[Nonblank, Number] | None = None
    vocabulary_reference: Nonblank | None = None
    mapping_reference: Nonblank | None = None
    legacy_sums: dict[Nonblank, Number] | None = None
    errors: list[Nonblank] = Field(default_factory=list)


class Prediction(Contract):
    schema_version: Literal['musa-benchmark-prediction-2.0.0'] = 'musa-benchmark-prediction-2.0.0'
    sample_id: SampleID
    audio_sha256: Sha256
    producer: Producer
    role: RolePrediction
    descriptors: Descriptors
    key_estimate: KeyEstimate = Field(default_factory=KeyEstimate)
    native_diagnostics: NativeDiagnostics = Field(default_factory=NativeDiagnostics)

    @model_validator(mode='after')
    def identity(self):
        if (self.sample_id, self.audio_sha256) != (self.descriptors.sample_id, self.descriptors.audio_sha256):
            raise ValueError('descriptor identity/hash mismatch')
        return self
