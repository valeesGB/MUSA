"""Load and validate the immutable judge protocol without inference or audio access."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def selection_digest(seed: int, split: str, control: str, *identity: str) -> str:
    """Protocol UTF-8, pipe-separated deterministic ordering key."""
    parts = (str(seed), split, control, *identity)
    if any('|' in part for part in parts):
        raise ValueError('selection identity cannot contain pipe')
    return hashlib.sha256('|'.join(parts).encode('utf-8')).hexdigest()


def validate_protocol(protocol: dict[str, Any]) -> None:
    """Reject split leakage or a materially incomplete numeric pilot contract."""
    splits = protocol['splits']
    expected_counts = {'development': 5, 'pilot': 5, 'final': 15}
    if set(splits) != set(expected_counts):
        raise ValueError('unexpected splits')
    seen: set[str] = set()
    for split, count in expected_counts.items():
        ids = splits[split]
        if len(ids) != count or len(set(ids)) != count or seen.intersection(ids):
            raise ValueError('split count, duplicate or leakage')
        seen.update(ids)
    if seen != {f'listen-{i:02d}' for i in range(1, 26)}:
        raise ValueError('query suite must cover listen-01 through listen-25')
    if protocol['top_k'] != 5 or protocol['systems'] != ['A', 'B', 'D']:
        raise ValueError('frozen retrieval membership changed')
    if protocol['pilot']['queries'] != 5 or protocol['final']['queries'] != 15:
        raise ValueError('query denominator changed')
    if protocol['final']['maximum_ranked_slots'] != 225:
        raise ValueError('final slot denominator changed')
    thresholds = protocol['pilot']['go_thresholds']
    if thresholds['minimum_repeat_units'] != 10 or thresholds['minimum_order_pairs'] != 10:
        raise ValueError('insufficient reliability sample contract')
    fractions = {k: v for k, v in thresholds.items() if not k.startswith('minimum_')}
    if set(fractions) != set(protocol['pilot']['metric_denominators']):
        raise ValueError('every threshold requires an explicit denominator')
    if any(type(v) not in (int, float) or not 0 <= v <= 1 for v in fractions.values()):
        raise ValueError('invalid fraction threshold')
    for dimension in ('musical_fit', 'production_usability'):
        if protocol['dimensions'][dimension]['caption_text'] is not False:
            raise ValueError('caption-only unsupported dimension enabled')
    if protocol['authorization']['paid_hosted_calls'] is not False:
        raise ValueError('paid calls prohibited')


def load_protocol(directory: Path | str) -> dict[str, Any]:
    """Verify exact bundle hashes before returning its validated JSON contract."""
    directory = Path(directory)
    freeze = json.loads((directory / 'freeze.json').read_text())
    expected = {'protocol.json', 'prompt.txt', 'caption_prompt.txt'}
    if set(freeze['files']) != expected:
        raise ValueError('unexpected frozen file set')
    for name, expected_hash in freeze['files'].items():
        if sha256_file(directory / name) != expected_hash:
            raise ValueError(f'frozen hash mismatch: {name}')
    protocol = json.loads((directory / 'protocol.json').read_text())
    validate_protocol(protocol)
    return protocol
