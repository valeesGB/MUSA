"""Checksummed inventory IO and frozen-plan/audio validation; no execution."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

from musa.retrieval.contracts.models import resolve_path
from typing import Literal
from musa.retrieval.contracts.models import Contract, Sha256
from .inventory_models import Inventory


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Envelope(Contract):
    schema_version: Literal['musa-generated-envelope-1'] = 'musa-generated-envelope-1'
    inventory_sha256: Sha256
    inventory: Inventory


def canonical(inventory: Inventory) -> bytes:
    return json.dumps(inventory.model_dump(mode='json'), sort_keys=True,
                      separators=(',', ':'), allow_nan=False).encode()


def validate_inventory(inventory: Inventory, plan_path: Path, audio_root: Path | None = None) -> dict:
    # Revalidate even model_copy/model_construct inputs, which bypass Pydantic checks.
    inventory = Inventory.model_validate_json(inventory.model_dump_json())
    from .plan import validate
    receipt = validate(plan_path)
    if (inventory.plan_sha256, inventory.protocol_sha256) != (receipt['plan_sha256'], receipt['protocol_sha256']):
        raise ValueError('inventory freeze hash mismatch')
    planned = json.loads(plan_path.read_text())['attempts']
    actual = [a.request.model_dump(exclude={'prompt'}) for a in inventory.attempts]
    if actual != planned:
        raise ValueError('inventory must preserve all 48 ordered scheduled requests and families')
    verified = 0
    if audio_root is not None:
        for asset in inventory.audio:
            path = resolve_path(audio_root, asset.path)
            if digest(path.read_bytes()) != asset.audio_sha256:
                raise ValueError(f'audio hash mismatch: {asset.sample_id}')
            if asset.technical_state == 'usable':
                import numpy as np
                import soundfile as sf
                pcm, rate = sf.read(path, always_2d=True)
                if (pcm.shape != (asset.frames, asset.channels) or rate != asset.sample_rate
                        or not pcm.size or not np.isfinite(pcm).all()):
                    raise ValueError(f'decoded audio mismatch: {asset.sample_id}')
            verified += 1
    return dict(attempts=len(inventory.attempts), audio=len(inventory.audio),
                audio_bytes_verified=audio_root is not None, verified_audio_files=verified,
                annotation_count=len(inventory.annotations),
                warning=None if audio_root is not None else 'Audio bytes were not verified (inventory-only validation).')


def export_inventory(inventory: Inventory, path: Path, *, plan_path: Path, audio_root: Path | None = None) -> dict:
    report = validate_inventory(inventory, plan_path, audio_root)
    envelope = Envelope(inventory_sha256=digest(canonical(inventory)), inventory=inventory)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.inventory-')
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(envelope.model_dump_json(indent=2) + '\n')
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return report


def load_inventory(path: Path, *, plan_path: Path, audio_root: Path | None = None) -> tuple[Inventory, dict]:
    envelope = Envelope.model_validate_json(path.read_bytes())
    if digest(canonical(envelope.inventory)) != envelope.inventory_sha256:
        raise ValueError('inventory checksum mismatch')
    report = validate_inventory(envelope.inventory, plan_path, audio_root)
    return envelope.inventory, report
