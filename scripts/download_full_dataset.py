#!/usr/bin/env python3
"""CLI script to download and manage the full MUSA Freesound Loop Dataset (FSLD / FSL10K).

Usage:
    python scripts/download_full_dataset.py [--extract] [--build-catalog-only]
"""

import argparse
import sys
from pathlib import Path

# Ensure src/ is in Python path
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from musa.core.config import Settings
from musa.core.logging import get_logger
from musa.data.pipeline import FSLDFullPipeline

logger = get_logger("musa.scripts.download_full_dataset")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download and catalog the complete Freesound Loop Dataset (FSLD / FSL10K, 8.84 GB).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--extract",
        action="store_true",
        help="Extract all audio .wav files from the downloaded archive into data/raw/fsld/full/audio/.",
    )
    parser.add_argument(
        "--build-catalog-only",
        action="store_true",
        help="Build the master full catalog (Parquet & CSV) without downloading the full archive.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force re-downloading existing archive or re-extracting files.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    settings = Settings()
    pipeline = FSLDFullPipeline(settings=settings)

    try:
        # Build catalog
        logger.info("Generating full dataset master catalog...")
        df = pipeline.build_full_catalog()
        logger.info(f"Full catalog ready with {len(df):,} loop entries.")

        if args.build_catalog_only:
            return 0

        # Download archive
        logger.info("Starting archive download with resume support...")
        zip_path = pipeline.download_archive(force=args.force)

        # Extract if requested
        if args.extract:
            logger.info("Extracting full audio dataset from archive...")
            extracted = pipeline.extract_audio_from_archive(force=args.force)
            logger.info(f"Successfully extracted {extracted:,} audio files to {settings.fsld_full_audio_dir}")

        logger.info("Full dataset ingestion task finished successfully.")
        return 0

    except KeyboardInterrupt:
        logger.warning("Download interrupted by user. Resumption state saved in .part file.")
        return 130
    except Exception as exc:
        logger.error(f"Download failed with error: {exc}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
