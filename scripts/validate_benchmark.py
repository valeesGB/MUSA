"""Verify the frozen benchmark before final evaluation; never rewrite the lock."""
import argparse
import json
from pathlib import Path
from musa.evaluation.benchmark import validate, verify_freeze

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--benchmark', type=Path, default=Path('benchmarks/v1'))
    args = parser.parse_args()
    print(json.dumps({'coverage':validate(args.benchmark), 'freeze':verify_freeze(args.benchmark)}, indent=2))
