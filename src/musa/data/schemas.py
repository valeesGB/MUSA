"""Pydantic data models and schemas for MUSA audio indexing and catalogs.

Directly reflects the metadata specifications in docs/experiments/datasets.md.
"""

from typing import Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


class FsldInstrumentation(BaseModel):
    """Boolean instrumentation flags from Freesound Loop Dataset annotations."""

    bass: bool = False
    percussion: bool = False
    chords: bool = False
    melody: bool = False
    fx: bool = False
    vocal: bool = False
    other: bool = False


class FsldAnnotation(BaseModel):
    """Schema for raw JSON annotation files in annotations.zip."""

    sound_id: int
    discard: bool = False
    save_for_later: bool = False
    instrumentation: FsldInstrumentation = Field(default_factory=FsldInstrumentation)
    defined_tempo: bool = False
    bpm: Optional[float] = None
    signature: Optional[str] = "4/4"
    well_cut: bool = True
    key: Optional[str] = "none"
    mode: Optional[str] = "none"
    genres: List[str] = Field(default_factory=list)
    comments: Optional[str] = ""

    @field_validator("bpm", mode="before")
    @classmethod
    def parse_bpm(cls, v) -> Optional[float]:
        """Convert string or numeric BPM values, returning None if invalid."""
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return float(v) if v > 0 else None
        if isinstance(v, str):
            v_clean = v.strip().replace(",", ".")
            try:
                val = float(v_clean)
                return val if val > 0 else None
            except ValueError:
                return None
        return None

    @property
    def is_valid_loop(self) -> bool:
        """A loop is valid if it is not marked discarded, is well-cut, and has defined tempo."""
        return not self.discard and self.well_cut and self.defined_tempo and (self.bpm is not None)

    @property
    def active_instruments(self) -> List[str]:
        """Return list of active instruments."""
        d = self.instrumentation.model_dump()
        return [k for k, v in d.items() if v]

    @property
    def is_single_instrument(self) -> bool:
        """Check if loop features exactly one primary instrument."""
        return len(self.active_instruments) == 1


class FsldMetadataEntry(BaseModel):
    """Schema for entries inside FSL10K metadata.json."""

    id: int
    name: str
    tags: List[str] = Field(default_factory=list)
    description: Optional[str] = ""
    license: Optional[str] = ""
    username: Optional[str] = ""
    num_ratings: int = 0
    num_downloads: int = 0


class CatalogEntry(BaseModel):
    """Local Catalog Schema conforming strictly to docs/experiments/datasets.md (Section 4).

    | Campo              | Tipo          | Origine       | Descrizione                                     |
    | sample_id          | VARCHAR(64)   | Sistema       | Hash SHA-256 univoco del file audio             |
    | file_path          | VARCHAR(255)  | File System   | Percorso relativo al file originale .wav        |
    | source_dataset     | VARCHAR(32)   | Metadati      | FSLD o MedleyDB                                 |
    | role               | VARCHAR(32)   | Ground Truth  | Ruolo strumentale (bass, drums, keys, ecc.)     |
    | bpm_gt             | FLOAT         | Ground Truth  | BPM annotato nel dataset di origine             |
    | bpm_librosa        | FLOAT         | librosa       | BPM stimato tramite librosa (popolato offline)  |
    | key_gt             | VARCHAR(8)    | Ground Truth  | Tonalità e modo annotati (es. Dm, C, F#m)       |
    | lfer               | FLOAT         | librosa       | Low-Frequency Energy Ratio (20-250 Hz / tot)    |
    | spectral_centroid  | FLOAT         | librosa       | Baricentro spettrale medio (Hz)                 |
    | rms_mean           | FLOAT         | librosa       | Livello energetico RMS medio                    |
    | text_tags          | TEXT          | Ground Truth  | Concatenazione di tag, genere e titolo per BM25 |
    | embedding_id       | INTEGER       | Vector DB     | Indice del vettore CLAP 512-dim                 |
    """

    sample_id: str
    file_path: str
    source_dataset: str = "FSLD"
    role: str
    bpm_gt: Optional[float] = None
    bpm_librosa: Optional[float] = None
    key_gt: Optional[str] = None
    lfer: Optional[float] = None
    spectral_centroid: Optional[float] = None
    rms_mean: Optional[float] = None
    text_tags: str
    embedding_id: Optional[int] = None
