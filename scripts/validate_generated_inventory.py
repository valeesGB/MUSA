#!/usr/bin/env python3
"""Validate a generated-data envelope offline; optionally verify audio bytes."""
import argparse
import json
from pathlib import Path
from musa.generated import load_inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory', type=Path)
    parser.add_argument('--plan', type=Path, default=Path('benchmarks/generated-v1/attempt-plan.json'))
    parser.add_argument('--audio-root', type=Path)
    args = parser.parse_args()
    _, report = load_inventory(args.inventory, plan_path=args.plan, audio_root=args.audio_root)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
