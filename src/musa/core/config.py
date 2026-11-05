"""Central configuration and path management for MUSA data pipelines."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple


def find_project_root() -> Path:
    """Locate the repository root directory by walking up from this file."""
    current = Path(__file__).resolve().parent
    for parent in [current] + list(current.parents):
        if (parent / "pyproject.toml").exists() or (parent / "AGENTS.md").exists():
            return parent
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    """Project-wide settings and immutable paths."""

    # Base paths
    root_dir: Path = field(default_factory=find_project_root)

    # Data paths
    @property
    def data_dir(self) -> Path:
        return self.root_dir / "data"

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_dir(self) -> Path:
        return self.data_dir / "processed"

    # FSLD dataset paths
    @property
    def fsld_raw_dir(self) -> Path:
        return self.raw_dir / "fsld"

    # Proxy dataset paths
    @property
    def fsld_proxy_dir(self) -> Path:
        return self.fsld_raw_dir / "proxy"

    @property
    def fsld_proxy_audio_dir(self) -> Path:
        return self.fsld_proxy_dir / "audio"

    # Backward compatibility alias
    @property
    def fsld_audio_dir(self) -> Path:
        return self.fsld_proxy_audio_dir

    # Full dataset paths
    @property
    def fsld_full_dir(self) -> Path:
        return self.fsld_raw_dir / "full"

    @property
    def fsld_full_zip_path(self) -> Path:
        return self.fsld_full_dir / self.fsl10k_zip_filename

    @property
    def fsld_full_audio_dir(self) -> Path:
        return self.fsld_full_dir / "audio"

    # Shared metadata and annotations
    @property
    def fsld_annotations_dir(self) -> Path:
        return self.fsld_raw_dir / "annotations"

    @property
    def fsld_metadata_path(self) -> Path:
        return self.fsld_raw_dir / "metadata.json"

    @property
    def fsld_cd_cache_path(self) -> Path:
        return self.fsld_raw_dir / "fsl10k_central_directory.bin"

    # Processed catalog outputs
    @property
    def fsld_catalog_parquet(self) -> Path:
        return self.processed_dir / "fsld_proxy_catalog.parquet"

    @property
    def fsld_catalog_csv(self) -> Path:
        return self.processed_dir / "fsld_proxy_catalog.csv"

    @property
    def fsld_full_catalog_parquet(self) -> Path:
        return self.processed_dir / "fsld_full_catalog.parquet"

    @property
    def fsld_full_catalog_csv(self) -> Path:
        return self.processed_dir / "fsld_full_catalog.csv"

    # Zenodo constants
    zenodo_record_id: str = "3967852"
    zenodo_api_url: str = "https://zenodo.org/api/records/3967852"
    annotations_filename: str = "annotations.zip"
    fsl10k_zip_filename: str = "FSL10K.zip"

    # Proxy dataset sampling parameters
    default_seed: int = 42
    default_quota_per_role: int = 100
    target_roles: Tuple[str, ...] = ("bass", "drums", "keys", "lead")

    # Mapping raw annotation keys to MUSA standardized roles
    instrumentation_to_role: Dict[str, str] = field(
        default_factory=lambda: {
            "bass": "bass",
            "percussion": "drums",
            "chords": "keys",
            "melody": "lead",
        }
    )


def get_settings() -> Settings:
    """Return an instance of Settings."""
    return Settings()
