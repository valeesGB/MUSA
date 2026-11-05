"""End-to-end audit fixtures: immutable inputs, conservative labels, and failures."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pandas as pd
import pytest

from musa.data.audit import INSTRUMENTS, annotation_findings, run_audit
from musa.data.catalog import format_key_scale
from musa.data.schemas import CatalogEntry


@pytest.mark.parametrize("key,mode,expected", [
    (" c# ", " MIN ", "C#m"), ("Bb", "minor", "Bbm"), ("g", " maj ", "G"),
    ("F#", "MAJOR", "F#"), ("C", "dorian", None), ("C", None, None),
    ("H", "major", None), ("none", "min", None), (None, "major", None),
    ("C", "none", None), ("Cmm", "major", None),
])
def test_key_format(key, mode, expected):
    assert format_key_scale(key, mode) == expected


def record(**updates):
    result = dict(discard=False, well_cut=True, defined_tempo=True, bpm="120", key="C", mode="min", instrumentation={k:k == "bass" for k in INSTRUMENTS})
    result.update(updates)
    return result


def fixture(root, records=None):
    raw = root / "data/raw/fsld"
    raw.mkdir(parents=True)
    processed = root / "data/processed"
    processed.mkdir(parents=True)
    records = records if records is not None else {1:[record()]}
    ids = sorted(set(records) | {1})
    (raw / "metadata.json").write_text(json.dumps({str(i):{"name":"bass loop", "tags":[]} for i in ids}))
    with zipfile.ZipFile(raw / "annotations.zip", "w") as archive:
        for sid, items in records.items():
            for n, item in enumerate(items):
                name = f"annotations/{n}/sound-{sid}.json"
                payload = json.dumps(item)
                archive.writestr(name, payload)
                path = raw / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(payload)
    # Always ensure an extracted directory even when no annotations exist.
    (raw / "annotations").mkdir(exist_ok=True)
    for catalog in ("proxy", "full"):
        (raw / catalog / "audio").mkdir(parents=True)
        rows = []
        for sid in ids:
            payload = b"same bytes for duplicate fixture"
            path = raw / catalog / "audio" / f"{sid}.wav"
            path.write_bytes(payload)
            rows.append(CatalogEntry(sample_id=hashlib.sha256(payload).hexdigest() if catalog == "proxy" else f"fsld_full_{sid}", file_path=str(path.relative_to(root)), role="bass", bpm_gt=120, key_gt="C", text_tags="unchanged").model_dump())
        frame = pd.DataFrame(rows)
        frame.to_csv(processed/f"fsld_{catalog}_catalog.csv", index=False)
        frame.to_parquet(processed/f"fsld_{catalog}_catalog.parquet", index=False)
    with zipfile.ZipFile(raw / "full/FSL10K.zip", "w") as archive:
        for sid in ids:
            archive.writestr(f"audio/wav/{sid}_user.wav", b"same bytes for duplicate fixture")
    return raw, processed


def load(output, name="summary"):
    return json.loads((output/(name+".json")).read_text())


def test_complete_audit_corrections_and_repeatability(tmp_path):
    raw, processed = fixture(tmp_path)
    originals = {p:p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    output = tmp_path / "audit"
    assert run_audit(tmp_path, output) == 0
    summary = load(output)
    assert summary["catalogs"]["proxy"]["eligible"] == {"role":1,"bpm":1,"key":1}
    assert summary["catalogs"]["full"]["corrections"] == 1
    assert len(summary["duplicate_byte_groups"]) == 1
    assert summary["proxy_full_overlap"] == [{"source_sound_id":1,"hash_match":True,"label_mismatches":[],"mismatched_values":{}}]
    for catalog in ("proxy", "full"):
        before = pd.read_parquet(processed/f"fsld_{catalog}_catalog.parquet")
        after = pd.read_parquet(output/f"fsld_{catalog}_catalog.corrected.parquet")
        pd.testing.assert_frame_equal(before.drop(columns="key_gt"), after.drop(columns="key_gt"))
        assert after.key_gt.tolist() == ["Cm"]
    assert all(p.read_bytes() == content for p,content in originals.items())
    comparable = {p.name:p.read_bytes() for p in output.iterdir() if p.name != "run.json"}
    assert run_audit(tmp_path, output) == 0
    assert comparable == {p.name:p.read_bytes() for p in output.iterdir() if p.name != "run.json"}
    for p in output.glob("*.json"):
        json.loads(p.read_text(), parse_constant=lambda s: pytest.fail(s))


def test_disagreements_and_mixed_source_pair():
    items = [record(mode="none", bpm="100"), record(key="none", mode="maj", bpm="140", defined_tempo=False, instrumentation={k:k == "chords" for k in INSTRUMENTS})]
    d = annotation_findings(items)
    assert d["mixed_key_mode_sources"] and d["tempo_any_not_all"]
    assert d["even_bpm_upper_middle"]
    assert set(d["tied_instruments"]) == {"bass", "chords"}
    assert "conflicting_bpm" in d["bpm_reasons"]
    assert "missing_or_invalid_key_pair" in d["key_reasons"]
    assert "nonunanimous_instrument_flags" in d["role_reasons"]
    assert d["corrected_key"] == "C"
    assert annotation_findings([record(bpm="inf")])["parsed_bpms"] == [None]
    assert annotation_findings([record(bpm="NaN")])["parsed_bpms"] == [None]


def test_inferred_and_fallback_roles(tmp_path):
    raw, processed = fixture(tmp_path, records={})
    output = tmp_path / "audit"
    assert run_audit(tmp_path, output) == 0
    assert load(output)["catalogs"]["full"]["role_origins"] == {"metadata_keyword_inference":1}
    table = pd.read_parquet(output / "field_provenance.parquet")
    assert not table.eligible.any()
    (raw / "metadata.json").write_text('{"1":{"name":"neutral","tags":[]}}')
    for ext, reader in (("csv", pd.read_csv), ("parquet", pd.read_parquet)):
        p = processed / f"fsld_full_catalog.{ext}"
        frame = reader(p)
        frame["role"] = "other"
        getattr(frame, "to_"+ext)(p, index=False)
    assert run_audit(tmp_path, output) == 0
    assert load(output)["catalogs"]["full"]["role_origins"] == {"fallback":1}


@pytest.mark.parametrize("fault,kind", [
    ("missing_audio", "missing_audio"), ("malformed_annotation", "malformed_annotation"),
    ("missing_metadata", "invalid_json"), ("catalog_difference", "catalog_pair_values"),
    ("hash_mismatch", "proxy_full_hash_mismatch"), ("invalid_id", "sample_id_mismatch"),
    ("archive_difference", "annotation_archive_directory_difference"),
    ("invalid_json_shape", "malformed_annotation"),
    ("bad_archive", "invalid_audio_archive"),
])
def test_structural_failures_write_reports(tmp_path, fault, kind):
    raw, processed = fixture(tmp_path)
    if fault == "missing_audio":
        (raw / "full/audio/1.wav").unlink()
    elif fault in {"malformed_annotation", "invalid_json_shape"}:
        (raw / "annotations/0/sound-1.json").write_text("{" if fault == "malformed_annotation" else '[]')
    elif fault == "missing_metadata":
        (raw / "metadata.json").unlink()
    elif fault in {"catalog_difference", "invalid_id"}:
        p = processed / "fsld_proxy_catalog.csv"
        frame = pd.read_csv(p)
        frame.loc[0, "role" if fault == "catalog_difference" else "sample_id"] = "wrong"
        frame.to_csv(p, index=False)
        if fault == "invalid_id":
            frame.to_parquet(p.with_suffix(".parquet"), index=False)
    elif fault == "hash_mismatch":
        (raw / "full/audio/1.wav").write_bytes(b"different")
    elif fault == "archive_difference":
        (raw / "annotations/0/sound-1.json").unlink()
    elif fault == "bad_archive":
        (raw / "full/FSL10K.zip").write_bytes(b"invalid")
    output = tmp_path / "audit"
    assert run_audit(tmp_path, output) == 1
    assert kind in {e["kind"] for e in load(output, "exceptions")}
    assert (output / "field_provenance.parquet").exists()


def test_missing_inputs_and_invalid_invocation(tmp_path):
    assert run_audit(tmp_path, tmp_path/"audit") == 1
    with pytest.raises(ValueError):
        run_audit(tmp_path, tmp_path/"data/raw/fsld")
    script = Path(__file__).resolve().parents[1] / "scripts/audit_fsld_catalogs.py"
    assert subprocess.run([sys.executable, str(script), "--root", str(tmp_path/"absent")], capture_output=True).returncode == 2


def test_duplicate_audio_and_unexplained_labels(tmp_path):
    fixture(tmp_path, records={1:[record()],2:[record(key="D")]})
    output = tmp_path/"audit"
    # Two proxy rows have the same hash ID: preserve and flag the collision.
    assert run_audit(tmp_path, output) == 1
    summary = load(output)
    assert summary["within_catalog_duplicate_groups"] == {"proxy":1,"full":1}
    assert "unexplained_catalog_key" in {e["kind"] for e in load(output, "exceptions")}
    changes = load(output, "field_changes")
    assert not any(c["row"] == 1 for c in changes)


def test_source_flags_and_unknown_other():
    item = record()
    del item["instrumentation"]["other"]
    assert annotation_findings([item])["role_reasons"] == []
    del item["instrumentation"]["vocal"]
    assert "incomplete_instrument_flags" in annotation_findings([item])["role_reasons"]
    item = record()
    item["instrumentation"]["other"] = "Typewriter"
    d = annotation_findings([item])
    assert "incomplete_instrument_flags" in d["role_reasons"]
    assert "other" in d["active_instruments"]


def test_order_sensitivity_and_exclusions(tmp_path):
    a, b = record(), record(key="D", mode="maj", bpm="140", defined_tempo=False)
    forward, reverse = annotation_findings([a,b]), annotation_findings([b,a])
    assert forward["key_order_sensitive"]
    assert forward["corrected_key"] != reverse["corrected_key"]
    assert forward["bpm_reasons"] and forward["key_reasons"]
    raw, _ = fixture(tmp_path, records={1:[record(discard=True, well_cut=False)]})
    output = tmp_path/"audit"
    assert run_audit(tmp_path, output) == 0
    table = pd.read_parquet(output/"field_provenance.parquet")
    assert not table.eligible.any()
    assert all({"discard_annotation", "poorly_cut_annotation"} <= set(json.loads(s)) for s in table.exclusion_reasons_json)


def test_nonfinite_bpm_raw_is_strict_json(tmp_path):
    fixture(tmp_path, records={1:[record(bpm=float("inf"))]})
    output = tmp_path/"audit"
    assert run_audit(tmp_path, output) == 0
    table = pd.read_parquet(output/"field_provenance.parquet")
    assert not table.loc[table.field == "bpm", "eligible"].any()
    raw = pd.read_parquet(output/"raw_annotations.parquet")
    for value in raw.raw_json:
        json.loads(value, parse_constant=lambda s: pytest.fail(s))


def test_empty_audio_and_csv_parquet_missing_columns(tmp_path):
    raw, processed = fixture(tmp_path)
    (raw/"full/audio/1.wav").write_bytes(b"")
    output = tmp_path/"audit"
    assert run_audit(tmp_path, output) == 1
    table = pd.read_parquet(output/"field_provenance.parquet")
    assert not table.loc[table.catalog == "full", "eligible"].any()
    p = processed/"fsld_proxy_catalog.parquet"
    pd.read_parquet(p).drop(columns="key_gt").to_parquet(p, index=False)
    assert run_audit(tmp_path, output) == 1
    assert "catalog_missing_columns" in {e["kind"] for e in load(output,"exceptions")}
