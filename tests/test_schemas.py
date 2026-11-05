"""Unit tests for MUSA data schemas and validation."""

import pytest
from musa.data.schemas import CatalogEntry, FsldAnnotation, FsldInstrumentation, FsldMetadataEntry


def test_fsld_instrumentation_defaults():
    inst = FsldInstrumentation()
    assert not inst.bass
    assert not inst.percussion
    assert not inst.chords
    assert not inst.melody


def test_fsld_annotation_bpm_parsing():
    # Valid float
    a1 = FsldAnnotation(sound_id=1, bpm=120.0)
    assert a1.bpm == 120.0

    # Valid string with comma or dot
    a2 = FsldAnnotation(sound_id=2, bpm="128,5")
    assert a2.bpm == 128.5

    # Invalid string
    a3 = FsldAnnotation(sound_id=3, bpm="unknown")
    assert a3.bpm is None

    # Zero or negative BPM
    a4 = FsldAnnotation(sound_id=4, bpm=0)
    assert a4.bpm is None


def test_fsld_annotation_validity_rules():
    # Valid loop
    valid = FsldAnnotation(
        sound_id=10,
        discard=False,
        well_cut=True,
        defined_tempo=True,
        bpm=120.0,
        instrumentation=FsldInstrumentation(bass=True),
    )
    assert valid.is_valid_loop
    assert valid.is_single_instrument
    assert valid.active_instruments == ["bass"]

    # Discarded loop
    discarded = FsldAnnotation(
        sound_id=11,
        discard=True,
        well_cut=True,
        defined_tempo=True,
        bpm=120.0,
    )
    assert not discarded.is_valid_loop

    # Poorly cut loop
    poorly_cut = FsldAnnotation(
        sound_id=12,
        discard=False,
        well_cut=False,
        defined_tempo=True,
        bpm=120.0,
    )
    assert not poorly_cut.is_valid_loop


def test_catalog_entry_schema():
    entry = CatalogEntry(
        sample_id="a1b2c3d4e5" * 6 + "abcd",
        file_path="data/raw/fsld/audio/100.wav",
        source_dataset="FSLD",
        role="bass",
        bpm_gt=124.0,
        bpm_librosa=None,
        key_gt="Dm",
        text_tags="synth bass, 124 bpm, electronic",
    )
    dumped = entry.model_dump()
    assert dumped["sample_id"].startswith("a1b2")
    assert dumped["role"] == "bass"
    assert dumped["bpm_gt"] == 124.0
    assert dumped["key_gt"] == "Dm"
    assert dumped["bpm_librosa"] is None
