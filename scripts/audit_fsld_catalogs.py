#!/usr/bin/env python3
"""Audit local FSLD inputs without network access or input mutation."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from musa.data.audit import run_audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/fsld_audit"))
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error("root must be an existing directory")
    try:
        return run_audit(args.root, args.output_dir)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
