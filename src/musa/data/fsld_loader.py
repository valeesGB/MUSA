"""Loader and parser for Freesound Loop Dataset annotations and metadata."""

import json
import zipfile
from collections import defaultdict, Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from musa.core.logging import get_logger
from musa.data.schemas import FsldAnnotation, FsldInstrumentation, FsldMetadataEntry

logger = get_logger("musa.fsld_loader")


class FsldDataLoader:
    """Parser and consolidator for FSLD expert annotations and catalog metadata."""

    @staticmethod
    def load_annotations_from_zip(zip_path: Path) -> Dict[int, FsldAnnotation]:
        """Load and consolidate expert annotations from annotations.zip."""
        logger.info(f"Loading annotations from archive: {zip_path}")
        sound_raw_records: Dict[int, List[dict]] = defaultdict(list)

        with zipfile.ZipFile(zip_path, "r") as z:
            for name in z.namelist():
                if name.endswith(".json") and "sound-" in name:
                    try:
                        sid_str = name.split("sound-")[-1].split(".json")[0]
                        sid = int(sid_str)
                        content = json.loads(z.read(name).decode("utf-8"))
                        sound_raw_records[sid].append(content)
                    except Exception as e:
                        logger.debug(f"Skipping malformed annotation entry {name}: {e}")

        logger.info(f"Loaded {sum(len(v) for v in sound_raw_records.values())} raw annotation files for {len(sound_raw_records)} unique sounds")
        return FsldDataLoader.consolidate_annotations(sound_raw_records)

    @staticmethod
    def load_annotations_from_dir(annotations_dir: Path) -> Dict[int, FsldAnnotation]:
        """Load and consolidate annotations from an extracted folder."""
        logger.info(f"Loading annotations from directory: {annotations_dir}")
        sound_raw_records: Dict[int, List[dict]] = defaultdict(list)

        for json_file in annotations_dir.rglob("sound-*.json"):
            try:
                sid_str = json_file.stem.split("sound-")[-1]
                sid = int(sid_str)
                with open(json_file, "r", encoding="utf-8") as f:
                    content = json.load(f)
                sound_raw_records[sid].append(content)
            except Exception as e:
                logger.debug(f"Skipping malformed file {json_file}: {e}")

        return FsldDataLoader.consolidate_annotations(sound_raw_records)

    @staticmethod
    def consolidate_annotations(sound_raw_records: Dict[int, List[dict]]) -> Dict[int, FsldAnnotation]:
        """Replay the existing ingestion aggregation (not a consensus guarantee).

        Discard uses any; well_cut uses all with missing values defaulting true;
        defined_tempo uses any. Instrument votes accept ties (count >= n/2).
        Positive BPM values use the upper middle sorted value, regardless of
        defined_tempo. Key and mode independently use their first nonempty value
        and therefore depend on input order. See data.audit for provenance and
        conservative evaluation eligibility; these aggregation rules are retained.
        """
        consolidated: Dict[int, FsldAnnotation] = {}

        for sid, records in sound_raw_records.items():
            if not records:
                continue

            any_discard = any(r.get("discard", False) for r in records)
            all_well_cut = all(r.get("well_cut", True) for r in records)
            all_defined_tempo = any(r.get("defined_tempo", False) for r in records)

            # Consensus on instruments
            instrument_counts = Counter()
            genres_set = set()
            bpms = []
            keys = []
            modes = []

            for r in records:
                inst = r.get("instrumentation", {})
                for k, v in inst.items():
                    if v:
                        instrument_counts[k] += 1
                for g in r.get("genres", []):
                    if g:
                        genres_set.add(g.strip())

                # Collect BPM
                raw_bpm = r.get("bpm")
                if raw_bpm:
                    try:
                        bpm_val = float(str(raw_bpm).strip().replace(",", "."))
                        if bpm_val > 0:
                            bpms.append(bpm_val)
                    except ValueError:
                        pass

                raw_key = r.get("key")
                if raw_key and raw_key != "none":
                    keys.append(raw_key.strip())

                raw_mode = r.get("mode")
                if raw_mode and raw_mode != "none":
                    modes.append(raw_mode.strip())

            # Active instruments: threshold >= half of annotators
            threshold = len(records) / 2.0
            active_inst = {k: (count >= threshold) for k, count in instrument_counts.items()}
            instrumentation = FsldInstrumentation(
                bass=active_inst.get("bass", False),
                percussion=active_inst.get("percussion", False),
                chords=active_inst.get("chords", False),
                melody=active_inst.get("melody", False),
                fx=active_inst.get("fx", False),
                vocal=active_inst.get("vocal", False),
                other=active_inst.get("other", False),
            )

            # Median BPM if available
            bpm_final = sorted(bpms)[len(bpms) // 2] if bpms else None
            key_final = keys[0] if keys else "none"
            mode_final = modes[0] if modes else "none"

            annotation = FsldAnnotation(
                sound_id=sid,
                discard=any_discard,
                well_cut=all_well_cut,
                defined_tempo=all_defined_tempo,
                bpm=bpm_final,
                instrumentation=instrumentation,
                key=key_final,
                mode=mode_final,
                genres=sorted(list(genres_set)),
            )
            consolidated[sid] = annotation

        logger.info(f"Consolidated {len(consolidated)} clean sound annotations")
        return consolidated

    @staticmethod
    def load_metadata(metadata_path: Path) -> Dict[int, FsldMetadataEntry]:
        """Load and parse metadata.json."""
        logger.info(f"Loading metadata from {metadata_path}")
        with open(metadata_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        entries: Dict[int, FsldMetadataEntry] = {}
        for sid_key, val in raw_data.items():
            try:
                sid = int(sid_key)
                entry = FsldMetadataEntry(
                    id=sid,
                    name=val.get("name", f"Loop {sid}"),
                    tags=val.get("tags", []),
                    description=val.get("description", ""),
                    license=val.get("license", ""),
                    username=val.get("username", ""),
                    num_ratings=val.get("num_ratings", 0),
                    num_downloads=val.get("num_downloads", 0),
                )
                entries[sid] = entry
            except Exception as e:
                logger.debug(f"Skipping metadata entry {sid_key}: {e}")

        logger.info(f"Loaded metadata for {len(entries)} sounds")
        return entries
