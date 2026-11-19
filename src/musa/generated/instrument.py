"""Frozen inputs and portable evidence contracts for the RM-005 pilot."""

import hashlib
import json
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from musa.retrieval.contracts.artifacts import FileReference, file_hash

Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
PILOT = "single-instrument-v1"
EXPANDED = "single-instrument-expanded-v1"
PROTOCOLS = (PILOT, EXPANDED)
Split = Literal["development", "held-out"]
State = Literal["scheduled", "running", "usable", "generation_failed",
                "decode_failed", "interrupted_uncertain", "resource_exhausted"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, allow_inf_nan=False)


class Request(Record):
    attempt_id: str
    instrument_id: str
    seed: int
    split: Split
    prompt: str


class Query(Record):
    query_id: str
    instrument_id: str
    text: str


class Clip(Record):
    candidate_id: Digest
    file: FileReference
    pcm_sha256: Digest
    frames: int = Field(gt=0)
    channels: int = Field(gt=0)
    sample_rate: int = Field(gt=0)


class Attempt(Record):
    request: Request
    state: State = "scheduled"
    clip: Clip | None = None
    reason: str | None = None

    @model_validator(mode="after")
    def check_state(self):
        if (self.clip is not None) != (self.state == "usable"):
            raise ValueError("audio must belong to a usable attempt")
        failed = self.state not in ("scheduled", "running", "usable")
        if failed != bool(self.reason):
            raise ValueError("terminal failures require a reason")
        if self.clip and self.clip.candidate_id != candidate_id(self.request, self.clip.file.sha256):
            raise ValueError("invalid candidate identity")
        return self


class Ledger(Record):
    protocol_sha256: Digest
    configuration_sha256: Digest
    attempts: list[Attempt]
    elapsed_seconds: float = Field(default=0, ge=0)

    @model_validator(mode="after")
    def check_identities(self):
        ids = [row.request.attempt_id for row in self.attempts]
        pairs = [self.request_key(row.request) for row in self.attempts]
        if len(set(ids)) != len(ids) or len(set(pairs)) != len(pairs):
            raise ValueError("duplicate attempt identity")
        return self

    @staticmethod
    def request_key(request):
        return request.instrument_id, request.seed

    def check_plan(self, digest, plan):
        if self.protocol_sha256 != digest or [row.request for row in self.attempts] != plan:
            raise ValueError("ledger disagrees with frozen protocol")

    def check_splits(self):
        groups = {}
        for row in self.attempts:
            if row.clip:
                groups.setdefault(row.clip.pcm_sha256, set()).add(row.request.split)
        return sorted(digest for digest, splits in groups.items() if len(splits) > 1)


class Assessment(Record):
    candidate_id: Digest
    audio_sha256: Digest
    state: Literal["unsupported"] = "unsupported"


class AudioInput(Record):
    candidate_id: Digest
    audio_sha256: Digest


class Ranking(Record):
    query_id: str
    method: Literal["clap", "metadata", "random"]
    candidates: list[AudioInput]
    scores: list[float]

    @model_validator(mode="after")
    def check_rows(self):
        ids = {row.candidate_id for row in self.candidates}
        if len(ids) != len(self.candidates) or len(ids) != len(self.scores):
            raise ValueError("duplicate candidates or mismatched scores")
        return self


def candidate_id(request, sha256):
    return hashlib.sha256(f"{request.attempt_id}:{sha256}".encode()).hexdigest()


def load_protocol(repo, protocol=PILOT):
    if protocol not in PROTOCOLS:
        raise ValueError(f"unknown instrument protocol: {protocol}")
    root = repo / "benchmarks" / protocol
    receipt = root / "SHA256SUMS"
    for line in receipt.read_text().splitlines():
        digest, relative = line.split("  ", 1)
        if file_hash(repo / relative) != digest:
            raise ValueError(f"frozen input changed: {relative}")
    settings, attempts, queries = [
        json.loads((root / f"{name}.json").read_bytes())
        for name in ("settings", "attempts", "queries")
    ]
    return (file_hash(receipt), settings, [Request(**row) for row in attempts],
            [Query(**row) for row in queries])


def load_ledger(root: Path, repo: Path, protocol=PILOT):
    digest, _, plan, _ = load_protocol(repo, protocol)
    ledger = Ledger.model_validate_json((root / "ledger.json").read_bytes())
    ledger.check_plan(digest, plan)
    return ledger
