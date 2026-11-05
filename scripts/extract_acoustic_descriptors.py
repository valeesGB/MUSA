#!/usr/bin/env python3
"""Extract complete-loop CPU descriptors from a validated sample artifact."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.retrieval.acoustics import run_batch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sample-manifest', type=Path, default=Path('data/processed/retrieval_contracts/samples.manifest.json'))
    parser.add_argument('--sample-root', type=Path, default=Path('data/processed/retrieval_contracts'))
    parser.add_argument('--input-root', type=Path, default=Path('data/processed/fsld_audit'))
    parser.add_argument('--audio-root', type=Path, default=Path('.'))
    parser.add_argument('--catalog', choices=['proxy', 'full'], default='proxy')
    parser.add_argument('--cache-dir', type=Path, default=Path('data/processed/acoustic_cache'))
    parser.add_argument('--output-dir', type=Path, default=Path('data/processed/acoustic_descriptors'))
    args = parser.parse_args()
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    if subprocess.check_output(['git', 'status', '--porcelain'], text=True).strip():
        revision += '+working-tree'
    try:
        print(json.dumps(run_batch(**vars(args), producer_revision=revision), sort_keys=True))
    except (ValueError, OSError) as exc:
        parser.exit(1, f'extraction failed: {exc}\n')


if __name__ == '__main__':
    main()
