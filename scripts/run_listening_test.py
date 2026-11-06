#!/usr/bin/env python3
"""Launch the MUSA human listening evaluation web server."""
import argparse
from pathlib import Path
import sys

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from musa.evaluation.web.server import create_app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Bind port (default: 8000)",
    )
    parser.add_argument(
        "--trials",
        type=Path,
        default=Path("benchmarks/v1/listening_trials.json"),
        help="Path to precomputed listening trials JSON",
    )
    parser.add_argument(
        "--audio-root",
        type=Path,
        default=Path("."),
        help="Root directory for audio loop resolution",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/listening_sessions"),
        help="Output directory for submitted evaluator sessions",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable uvicorn reload",
    )
    args = parser.parse_args()

    trials_path = args.trials.resolve()
    audio_root = args.audio_root.resolve()
    output_dir = args.output.resolve()

    if not trials_path.is_file():
        print(f"Error: listening trials not found at {trials_path}", file=sys.stderr)
        print("Run `scripts/prepare_listening_trials.py` first to generate trials.", file=sys.stderr)
        return 1

    print("=" * 65)
    print("  MUSA Double-Blind Listening Evaluation Server")
    print("=" * 65)
    print(f"  Listening trials : {trials_path}")
    print(f"  Audio root       : {audio_root}")
    print(f"  Output directory : {output_dir}")
    print(f"  Interface URL    : http://{args.host}:{args.port}")
    print("=" * 65)

    app = create_app(trials_path=trials_path, audio_root=audio_root, output_dir=output_dir)
    uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
