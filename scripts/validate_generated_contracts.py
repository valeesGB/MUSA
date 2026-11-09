#!/usr/bin/env python3
"""Validate a portable generated artifact bundle without executing any pipeline."""
import argparse
import json
from pathlib import Path
from musa.generated import load_bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    manifest, records = load_bundle(args.manifest)
    print(json.dumps(dict(collection_id=manifest.collection_id, records=len(records), valid=True)))


if __name__ == '__main__':
    main()
