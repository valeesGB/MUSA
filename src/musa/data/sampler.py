"""Stratified deterministic sampling for the MUSA proxy dataset."""

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from musa.core.logging import get_logger
from musa.data.schemas import FsldAnnotation, FsldMetadataEntry
from musa.data.zenodo_client import RemoteZipEntry

logger = get_logger("musa.sampler")


@dataclass(frozen=True)
class ProxySample:
    """Selected audio loop sample for the proxy dataset."""

    sound_id: int
    role: str
    audio_zip_entry: RemoteZipEntry
    annotation: FsldAnnotation
    metadata: Optional[FsldMetadataEntry] = None


class ProxySampler:
    """Stratified sampler guaranteeing balanced representation across musical roles."""

    def __init__(
        self,
        quota_per_role: int = 100,
        seed: int = 42,
        role_mapping: Optional[Dict[str, str]] = None,
    ):
        self.quota_per_role = quota_per_role
        self.seed = seed
        self.role_mapping = role_mapping or {
            "bass": "bass",
            "percussion": "drums",
            "chords": "keys",
            "melody": "lead",
        }

    def sample(
        self,
        annotations: Dict[int, FsldAnnotation],
        metadata: Dict[int, FsldMetadataEntry],
        audio_entries: Dict[int, RemoteZipEntry],
    ) -> List[ProxySample]:
        """Perform stratified sampling across the target musical roles."""
        logger.info(f"Starting stratified sampling with seed={self.seed}, target quota={self.quota_per_role} per role")

        # Pool candidates by target role
        candidates_by_role: Dict[str, List[Tuple[bool, int, FsldAnnotation]]] = {
            target_role: [] for target_role in set(self.role_mapping.values())
        }

        for sid, annot in annotations.items():
            # Basic validation
            if not annot.is_valid_loop:
                continue

            # Must have corresponding audio file
            if sid not in audio_entries:
                continue

            active = annot.active_instruments
            is_single = len(active) == 1

            for raw_inst in active:
                if raw_inst in self.role_mapping:
                    target_role = self.role_mapping[raw_inst]
                    # Score priority: (is_single_instrument, has_key_info, sid)
                    has_key = annot.key is not None and annot.key != "none"
                    priority = (is_single, has_key)
                    candidates_by_role[target_role].append((priority, sid, annot))

        selected_samples: List[ProxySample] = []
        selected_ids: Set[int] = set()

        rng = random.Random(self.seed)

        for target_role, candidates in sorted(candidates_by_role.items()):
            # Sort deterministically by priority descending, then sound_id
            candidates.sort(key=lambda x: (x[0][0], x[0][1], -x[1]), reverse=True)

            # Group candidates: pure first, then multi
            pure_candidates = [c for c in candidates if c[0][0]]
            multi_candidates = [c for c in candidates if not c[0][0]]

            # Shuffle deterministically within groups
            rng.shuffle(pure_candidates)
            rng.shuffle(multi_candidates)
            ordered_candidates = pure_candidates + multi_candidates

            role_selected = 0
            for priority, sid, annot in ordered_candidates:
                if sid in selected_ids:
                    continue

                sample = ProxySample(
                    sound_id=sid,
                    role=target_role,
                    audio_zip_entry=audio_entries[sid],
                    annotation=annot,
                    metadata=metadata.get(sid),
                )
                selected_samples.append(sample)
                selected_ids.add(sid)
                role_selected += 1

                if role_selected >= self.quota_per_role:
                    break

            logger.info(f"Role '{target_role}': selected {role_selected}/{self.quota_per_role} samples (pure: {min(role_selected, len(pure_candidates))})")
            if role_selected < self.quota_per_role:
                logger.warning(f"Role '{target_role}' did not reach quota: {role_selected}/{self.quota_per_role}")

        # Sort final selection deterministically by role then sound_id
        selected_samples.sort(key=lambda s: (s.role, s.sound_id))
        logger.info(f"Total proxy samples selected: {len(selected_samples)}")
        return selected_samples
