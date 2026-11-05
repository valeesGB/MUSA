"""Catalog generator and exporter conforming to MUSA specifications."""

import hashlib
import re
from pathlib import Path
from typing import List, Optional

import pandas as pd

from musa.core.logging import get_logger
from musa.data.sampler import ProxySample
from musa.data.schemas import CatalogEntry

logger = get_logger("musa.catalog")


def compute_file_sha256(file_path: Path) -> str:
    """Compute standard SHA-256 hex digest of a file."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(64 * 1024):
            hasher.update(chunk)
    return hasher.hexdigest()


def format_key_scale(key: Optional[str], mode: Optional[str]) -> Optional[str]:
    """Format key and mode into standard musical notation (e.g. 'C', 'Dm', 'F#m')."""
    if not isinstance(key, str) or not isinstance(mode, str):
        return None
    tonic = key.strip()
    scale = mode.strip().lower()
    if not re.fullmatch(r"[A-Ga-g][#b]?", tonic):
        return None
    if scale not in {"min", "minor", "maj", "major"}:
        return None
    tonic = tonic[0].upper() + tonic[1:]
    return tonic + ("m" if scale in {"min", "minor"} else "")



def build_catalog_entry(sample: ProxySample, audio_path: Path, root_dir: Path) -> CatalogEntry:
    """Build a validated CatalogEntry from a ProxySample and its downloaded audio file."""
    sha256_hash = compute_file_sha256(audio_path)

    # Relative path from project root
    try:
        rel_path = str(audio_path.relative_to(root_dir))
    except ValueError:
        rel_path = str(audio_path)

    # Text tags for BM25
    text_elements = []
    if sample.metadata and sample.metadata.name:
        text_elements.append(sample.metadata.name)
    if sample.metadata and sample.metadata.tags:
        text_elements.extend(sample.metadata.tags)
    if sample.annotation and sample.annotation.genres:
        text_elements.extend(sample.annotation.genres)
    text_elements.append(sample.role)

    # Clean duplicates while preserving order
    seen = set()
    clean_tags = []
    for t in text_elements:
        t_clean = t.strip()
        if t_clean.lower() not in seen:
            seen.add(t_clean.lower())
            clean_tags.append(t_clean)
    text_tags_str = ", ".join(clean_tags)

    key_gt = format_key_scale(sample.annotation.key, sample.annotation.mode)

    return CatalogEntry(
        sample_id=sha256_hash,
        file_path=rel_path,
        source_dataset="FSLD",
        role=sample.role,
        bpm_gt=sample.annotation.bpm,
        bpm_librosa=None,  # Populated during offline feature extraction
        key_gt=key_gt,
        lfer=None,
        spectral_centroid=None,
        rms_mean=None,
        text_tags=text_tags_str,
        embedding_id=None,
    )


def export_catalog(entries: List[CatalogEntry], parquet_path: Path, csv_path: Path) -> pd.DataFrame:
    """Export catalog entries to Parquet and CSV files."""
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    records = [e.model_dump() for e in entries]
    df = pd.DataFrame(records)

    # Save to Parquet
    df.to_parquet(parquet_path, index=False, engine="pyarrow")
    logger.info(f"Exported Parquet catalog to {parquet_path} ({len(df)} rows)")

    # Save to CSV
    df.to_csv(csv_path, index=False)
    logger.info(f"Exported CSV catalog to {csv_path}")

    return df
