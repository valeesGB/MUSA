#!/usr/bin/env python3
"""CLI script to download and construct the MUSA proxy dataset.

Usage:
    python scripts/download_proxy_dataset.py [--quota-per-role 100] [--seed 42] [--max-workers 6]
"""

import argparse
import sys
from pathlib import Path

# Ensure src/ is in Python path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from musa.core.config import Settings
from musa.core.logging import get_logger
from musa.data.pipeline import FSLDProxyPipeline

logger = get_logger("musa.scripts.download_proxy_dataset")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download and index the MUSA Freesound Loop Dataset (FSLD) proxy subset.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--quota-per-role",
        type=int,
        default=100,
        help="Number of loops to sample per primary musical role (drums, bass, keys, lead).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for deterministic stratified sampling.",
    )
    parser.add_argument(
        "--max-workers",
        type=int,
        default=6,
        help="Number of concurrent worker threads for downloading audio loops.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-downloading existing files.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    settings = Settings()

    pipeline = FSLDProxyPipeline(settings=settings)
    try:
        df = pipeline.run(
            quota_per_role=args.quota_per_role,
            seed=args.seed,
            max_workers=args.max_workers,
            force=args.force,
        )
        logger.info(f"Done! Successfully created proxy dataset with {len(df)} samples.")
        return 0
    except KeyboardInterrupt:
        logger.warning("Pipeline interrupted by user.")
        return 130
    except Exception as exc:
        logger.error(f"Pipeline failed with error: {exc}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
