"""Unit tests for ProxySampler stratification and deterministic reproducibility."""

import pytest
from musa.data.sampler import ProxySampler
from musa.data.schemas import FsldAnnotation, FsldInstrumentation, FsldMetadataEntry
from musa.data.zenodo_client import RemoteZipEntry


def make_dummy_zip_entry(sid: int) -> RemoteZipEntry:
    return RemoteZipEntry(
        filename=f"audio/wav/{sid}_user.wav.wav",
        compression_method=8,
        compressed_size=1000,
        uncompressed_size=2000,
        local_header_offset=0,
    )


def test_proxy_sampler_stratification_and_determinism():
    # Construct synthetic annotations
    annotations = {}
    audio_entries = {}
    metadata = {}

    # 30 bass, 30 percussion, 30 chords, 30 melody, 10 discarded
    sid = 1
    for role_flag in ["bass", "percussion", "chords", "melody"]:
        for i in range(30):
            kwargs = {role_flag: True}
            annotations[sid] = FsldAnnotation(
                sound_id=sid,
                discard=False,
                well_cut=True,
                defined_tempo=True,
                bpm=120.0 + (i % 20),
                instrumentation=FsldInstrumentation(**kwargs),
                key="C",
                mode="major",
            )
            audio_entries[sid] = make_dummy_zip_entry(sid)
            metadata[sid] = FsldMetadataEntry(id=sid, name=f"Loop {sid}", tags=[role_flag])
            sid += 1

    # 10 discarded
    for i in range(10):
        annotations[sid] = FsldAnnotation(
            sound_id=sid,
            discard=True,
            well_cut=True,
            defined_tempo=True,
            bpm=120.0,
            instrumentation=FsldInstrumentation(bass=True),
        )
        audio_entries[sid] = make_dummy_zip_entry(sid)
        sid += 1

    # Sample with quota 10 per role
    sampler1 = ProxySampler(quota_per_role=10, seed=42)
    samples1 = sampler1.sample(annotations, metadata, audio_entries)

    assert len(samples1) == 40  # 10 * 4 roles
    role_counts = {}
    for s in samples1:
        role_counts[s.role] = role_counts.get(s.role, 0) + 1

    assert role_counts == {"bass": 10, "drums": 10, "keys": 10, "lead": 10}

    # Verify determinism across multiple runs with same seed
    sampler2 = ProxySampler(quota_per_role=10, seed=42)
    samples2 = sampler2.sample(annotations, metadata, audio_entries)
    assert [s.sound_id for s in samples1] == [s.sound_id for s in samples2]

    # Verify that different seed produces different ordering
    sampler3 = ProxySampler(quota_per_role=10, seed=999)
    samples3 = sampler3.sample(annotations, metadata, audio_entries)
    assert [s.sound_id for s in samples1] != [s.sound_id for s in samples3]
