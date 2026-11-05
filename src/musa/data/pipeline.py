"""End-to-end ingestion and sampling pipeline for MUSA Freesound Loop Dataset."""

import os
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
from tqdm import tqdm

from musa.core.config import Settings, get_settings
from musa.core.logging import get_logger
from musa.data.catalog import build_catalog_entry, export_catalog
from musa.data.fsld_loader import FsldDataLoader
from musa.data.sampler import ProxySampler, ProxySample
from musa.data.schemas import CatalogEntry
from musa.data.zenodo_client import RemoteZipEntry, ZenodoClient

logger = get_logger("musa.pipeline")


class FSLDProxyPipeline:
    """Orchestrates downloading, sampling, and catalog building for FSLD proxy dataset."""

    def __init__(self, settings: Optional[Settings] = None, client: Optional[ZenodoClient] = None):
        self.settings = settings or get_settings()
        self.client = client or ZenodoClient()
        self._record_data: Optional[dict] = None

    def prepare_directories(self) -> None:
        """Create required directory hierarchy."""
        self.settings.fsld_annotations_dir.mkdir(parents=True, exist_ok=True)
        self.settings.fsld_audio_dir.mkdir(parents=True, exist_ok=True)
        self.settings.processed_dir.mkdir(parents=True, exist_ok=True)

    def get_zenodo_files_map(self) -> Dict[str, dict]:
        """Fetch and return map of filename -> file metadata from Zenodo record."""
        if self._record_data is None:
            self._record_data = self.client.get_record(self.settings.zenodo_record_id)
        files = self._record_data.get("files", [])
        return {f["key"]: f for f in files}

    def fetch_annotations(self, force: bool = False) -> Path:
        """Download and extract annotations.zip if needed."""
        zip_path = self.settings.fsld_raw_dir / self.settings.annotations_filename

        # If annotations already extracted and not empty, skip
        existing_annots = list(self.settings.fsld_annotations_dir.glob("**/sound-*.json"))
        if existing_annots and not force:
            logger.info(f"Found {len(existing_annots)} existing annotations in {self.settings.fsld_annotations_dir}. Skipping download.")
            return zip_path

        # Check local /tmp cache or download
        tmp_cache = Path("/tmp/annotations.zip")
        if tmp_cache.exists() and not force:
            logger.info(f"Using cached archive from {tmp_cache}")
            zip_path.parent.mkdir(parents=True, exist_ok=True)
            if not zip_path.exists():
                import shutil
                shutil.copy(tmp_cache, zip_path)
        else:
            files_map = self.get_zenodo_files_map()
            annot_meta = files_map.get(self.settings.annotations_filename)
            if not annot_meta:
                raise ValueError(f"{self.settings.annotations_filename} not found in Zenodo record {self.settings.zenodo_record_id}")
            url = annot_meta["links"]["self"]
            size = annot_meta.get("size")
            self.client.download_file(url, zip_path, expected_size=size)

        # Extract
        logger.info(f"Extracting annotations to {self.settings.fsld_annotations_dir}...")
        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(self.settings.fsld_raw_dir)

        return zip_path

    def fetch_metadata(self, fsl10k_url: str, cd_entries: Dict[str, RemoteZipEntry], force: bool = False) -> Path:
        """Extract metadata.json from remote FSL10K.zip if not present locally."""
        dest = self.settings.fsld_metadata_path
        if dest.exists() and dest.stat().st_size > 0 and not force:
            logger.info(f"Using existing metadata catalog at {dest}")
            return dest

        entry = cd_entries.get("metadata.json")
        if not entry:
            raise KeyError("metadata.json entry not found in FSL10K central directory")

        logger.info(f"Extracting metadata.json ({entry.compressed_size:,} bytes compressed) from remote archive...")
        self.client.extract_entry_from_remote_zip(fsl10k_url, entry, dest)
        logger.info(f"Saved metadata.json to {dest}")
        return dest

    def get_audio_zip_entries(self, cd_entries: Dict[str, RemoteZipEntry]) -> Dict[int, RemoteZipEntry]:
        """Index available audio files by sound_id."""
        audio_by_sid: Dict[int, RemoteZipEntry] = {}
        for name, entry in cd_entries.items():
            if name.startswith("audio/wav/") and name.endswith(".wav"):
                filename = name[len("audio/wav/") :]
                sid_part = filename.split("_")[0]
                try:
                    sid = int(sid_part)
                    audio_by_sid[sid] = entry
                except ValueError:
                    continue
        logger.info(f"Indexed {len(audio_by_sid)} audio files in remote archive")
        return audio_by_sid

    def download_sample_audio(
        self,
        samples: List[ProxySample],
        fsl10k_url: str,
        max_workers: int = 4,
        force: bool = False,
    ) -> List[Tuple[ProxySample, Path]]:
        """Download audio loops concurrently with progress tracking."""
        downloaded: List[Tuple[ProxySample, Path]] = []
        to_download: List[Tuple[ProxySample, Path]] = []

        for sample in samples:
            dest_wav = self.settings.fsld_audio_dir / f"{sample.sound_id}.wav"
            if dest_wav.exists() and dest_wav.stat().st_size > 0 and not force:
                downloaded.append((sample, dest_wav))
            else:
                to_download.append((sample, dest_wav))

        if not to_download:
            logger.info(f"All {len(downloaded)} proxy audio files already exist locally in {self.settings.fsld_audio_dir}")
            return downloaded

        logger.info(f"Downloading {len(to_download)} audio files ({len(downloaded)} already cached)...")

        def _fetch_one(sample_and_dest: Tuple[ProxySample, Path]) -> Tuple[ProxySample, Path]:
            s, target_path = sample_and_dest
            self.client.extract_entry_from_remote_zip(fsl10k_url, s.audio_zip_entry, target_path)
            return (s, target_path)

        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(_fetch_one, item) for item in to_download]
            with tqdm(total=len(futures), desc="Downloading proxy loops", unit="loop") as pbar:
                for future in as_completed(futures):
                    try:
                        res = future.result()
                        downloaded.append(res)
                    except Exception as err:
                        logger.error(f"Error downloading sample: {err}")
                    pbar.update(1)

        downloaded.sort(key=lambda x: (x[0].role, x[0].sound_id))
        return downloaded

    def run(
        self,
        quota_per_role: int = 100,
        seed: int = 42,
        max_workers: int = 6,
        force: bool = False,
    ) -> pd.DataFrame:
        """Execute full end-to-end data engineering pipeline."""
        logger.info("==================================================")
        logger.info("Starting MUSA FSLD Proxy Dataset Pipeline")
        logger.info(f"Target: {quota_per_role} samples/role across 4 roles (seed={seed})")
        logger.info("==================================================")

        self.prepare_directories()

        # 1. Fetch Annotations
        self.fetch_annotations(force=force)

        # 2. Inspect Zenodo Record & Remote Zip Central Directory
        files_map = self.get_zenodo_files_map()
        fsl10k_meta = files_map.get(self.settings.fsl10k_zip_filename)
        if not fsl10k_meta:
            raise KeyError(f"{self.settings.fsl10k_zip_filename} not found in Zenodo record")

        fsl10k_url = fsl10k_meta["links"]["self"]
        fsl10k_size = fsl10k_meta["size"]

        cd_entries = self.client.get_zip_central_directory(
            zip_url=fsl10k_url,
            total_zip_size=fsl10k_size,
            cache_path=self.settings.fsld_cd_cache_path,
        )

        # 3. Fetch metadata.json
        self.fetch_metadata(fsl10k_url, cd_entries, force=force)

        # 4. Load Annotations & Metadata
        annotations = FsldDataLoader.load_annotations_from_dir(self.settings.fsld_annotations_dir)
        metadata = FsldDataLoader.load_metadata(self.settings.fsld_metadata_path)
        audio_by_sid = self.get_audio_zip_entries(cd_entries)

        # 5. Stratified Sampling
        sampler = ProxySampler(quota_per_role=quota_per_role, seed=seed)
        selected_samples = sampler.sample(annotations, metadata, audio_by_sid)

        # 6. Download Audio Loops
        downloaded_samples = self.download_sample_audio(
            samples=selected_samples,
            fsl10k_url=fsl10k_url,
            max_workers=max_workers,
            force=force,
        )

        # 7. Build Local Catalog Entries
        logger.info("Generating catalog entries and computing SHA-256 hashes...")
        catalog_entries: List[CatalogEntry] = []
        for sample, audio_path in downloaded_samples:
            entry = build_catalog_entry(sample, audio_path, self.settings.root_dir)
            catalog_entries.append(entry)

        # 8. Export to Parquet and CSV
        df = export_catalog(
            entries=catalog_entries,
            parquet_path=self.settings.fsld_catalog_parquet,
            csv_path=self.settings.fsld_catalog_csv,
        )

        logger.info("==================================================")
        logger.info("Pipeline Complete!")
        logger.info(f"Total loops cataloged: {len(df)}")
        logger.info(f"Role distribution:\n{df['role'].value_counts().to_string()}")
        logger.info(f"Parquet catalog: {self.settings.fsld_catalog_parquet}")
        logger.info(f"CSV catalog:     {self.settings.fsld_catalog_csv}")
        logger.info("==================================================")

        return df
