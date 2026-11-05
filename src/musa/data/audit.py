"""Offline FSLD audit. Inputs are immutable; corrections are separate exports.

Policy v1 measures annotation agreement, never independent musical correctness.
Raw record order is retained because the ingestion consolidator is order sensitive.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from importlib.metadata import version
import json
import hashlib
import math
from pathlib import Path
import platform
import re
import subprocess
import zipfile

import pandas as pd

from musa.data.catalog import compute_file_sha256, format_key_scale
from musa.data.fsld_loader import FsldDataLoader
from musa.data.schemas import CatalogEntry, FsldInstrumentation

AUDIT_VERSION = "1.0.0"
POLICY_VERSION = "fsld-conservative-1"
INSTRUMENTS = tuple(FsldInstrumentation.model_fields)
REQUIRED_INSTRUMENTS = tuple(k for k in INSTRUMENTS if k != "other")
ROLE_MAP = {"bass": "bass", "percussion": "drums", "chords": "keys", "melody": "lead"}


def clean(value):
    """JSON-safe scalars, retaining nonfinite raw values as explicit strings."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if value is pd.NA or value is None:
        return None
    if hasattr(value, "item"):
        return clean(value.item())
    return value


def dumps(value):
    return json.dumps(clean(value), sort_keys=True, allow_nan=False)


def missing(value):
    return value is None or (not isinstance(value, (dict, list)) and bool(pd.isna(value)))


def equal(a, b):
    return (missing(a) and missing(b)) or (not missing(a) and not missing(b) and a == b)


def parse_bpm(value):
    try:
        if isinstance(value, bool):
            return None
        result = float(str(value).strip().replace(",", "."))
        return result if math.isfinite(result) and result > 0 else None
    except (ValueError, TypeError):
        return None


def selected_pair(records):
    # Exact current selection semantics: independently take the first nonempty value.
    keys = [r["key"].strip() for r in records if r.get("key") and r["key"] != "none"]
    modes = [r["mode"].strip() for r in records if r.get("mode") and r["mode"] != "none"]
    return (keys[0] if keys else "none", modes[0] if modes else "none")


def legacy_key(key, mode):
    if not key or key.lower() == "none":
        return None
    return key.strip().capitalize() + ("m" if mode and mode.lower() == "minor" else "")


def annotation_findings(records):
    """Consolidation diagnostics and conservative per-field agreement checks."""
    n = len(records)
    votes = {k: sum(bool(r.get("instrumentation", {}).get(k)) for r in records) for k in INSTRUMENTS}
    active = [k for k in INSTRUMENTS if n and votes[k] >= n / 2]
    complete = bool(n) and all(all(type(r.get("instrumentation", {}).get(k)) is bool for k in REQUIRED_INSTRUMENTS) and ("other" not in r.get("instrumentation", {}) or type(r["instrumentation"]["other"]) is bool) for r in records)
    unanimous = complete and all(v in (0, n) for v in votes.values())
    bpms = [parse_bpm(r.get("bpm")) for r in records]
    pairs = [format_key_scale(r.get("key"), r.get("mode")) for r in records]
    role_reasons, bpm_reasons, key_reasons = [], [], []
    if not complete:
        role_reasons.append("incomplete_instrument_flags")
    if not unanimous:
        role_reasons.append("nonunanimous_instrument_flags")
    if len(active) != 1:
        role_reasons.append("not_single_instrument")
    if len(active) != 1 or active[0] not in ROLE_MAP:
        role_reasons.append("unsupported_role_mapping")
    if not n or not all(r.get("defined_tempo") is True for r in records):
        bpm_reasons.append("tempo_not_unanimously_defined")
    if not n or any(v is None for v in bpms):
        bpm_reasons.append("missing_invalid_or_nonfinite_bpm")
    if len(set(bpms)) > 1:
        bpm_reasons.append("conflicting_bpm")
    if not n or any(v is None for v in pairs):
        key_reasons.append("missing_or_invalid_key_pair")
    if len(set(pairs)) > 1:
        key_reasons.append("conflicting_key_pairs")
    key, mode = selected_pair(records)
    key_sources = [i for i, r in enumerate(records) if r.get("key") and r["key"] != "none"]
    mode_sources = [i for i, r in enumerate(records) if r.get("mode") and r["mode"] != "none"]
    return {
        "annotation_count": n,
        "votes": votes,
        "active_instruments": active,
        "tied_instruments": [k for k, v in votes.items() if n and v == n / 2],
        "tempo_any_not_all": any(r.get("defined_tempo", False) for r in records) and not all(r.get("defined_tempo", False) for r in records),
        "parsed_bpms": bpms,
        "normalized_pairs": pairs,
        "even_bpm_upper_middle": bool(n) and len([v for v in bpms if v is not None]) % 2 == 0 and any(v is not None for v in bpms),
        "mixed_key_mode_sources": bool(key_sources and mode_sources and key_sources[0] != mode_sources[0]),
        "key_order_sensitive": len({str(r.get("key")) for r in records if r.get("key") and r["key"] != "none"}) > 1 or len({str(r.get("mode")) for r in records if r.get("mode") and r["mode"] != "none"}) > 1,
        "selected_key": key,
        "selected_mode": mode,
        "corrected_key": format_key_scale(key, mode),
        "legacy_key": legacy_key(key, mode),
        "role_reasons": role_reasons,
        "bpm_reasons": bpm_reasons,
        "key_reasons": key_reasons,
    }


def inferred_role(metadata):
    text = " ".join([*metadata.get("tags", []), metadata.get("name", "")]).lower()
    for role, words in (("bass", ["bass"]), ("drums", ["drum", "beat", "percussion"]), ("keys", ["piano", "organ", "chord", "key", "string", "pad", "harmony"]), ("lead", ["guitar", "lead", "synth", "solo", "melody", "riff"])):
        if any(word in text for word in words):
            return role
    return None


def run_audit(root: Path, output_dir: Path) -> int:
    root, output_dir = root.resolve(), output_dir.resolve()
    raw = root / "data/raw/fsld"
    # Refuse to overwrite an input tree, even with an unfortunate CLI argument.
    if output_dir == root or raw == output_dir or raw in output_dir.parents or output_dir == root / "data/processed":
        raise ValueError("output-dir must be a separate report directory outside raw inputs")
    started_at = datetime.now(timezone.utc).isoformat()
    output_dir.mkdir(parents=True, exist_ok=True)
    exceptions, manifest, hashes = [], [], {}

    def problem(kind, **details):
        exceptions.append({"kind": kind, **clean(details)})

    def fingerprint(path):
        path = path.resolve()
        key = str(path.relative_to(root))
        if key not in hashes:
            try:
                hashes[key] = compute_file_sha256(path)
                manifest.append({"path": key, "bytes": path.stat().st_size, "sha256": hashes[key]})
            except OSError as exc:
                problem("unreadable_input", path=key, error=str(exc))
                hashes[key] = None
        return hashes[key]

    def read_json(path):
        fingerprint(path)
        try:
            return json.loads(path.read_text())
        except (ValueError, OSError) as exc:
            problem("invalid_json", path=str(path.relative_to(root)), error=str(exc))
            return {}

    metadata_raw = read_json(raw / "metadata.json")
    metadata = {}
    if not isinstance(metadata_raw, dict):
        problem("invalid_metadata", error="expected an object keyed by sound ID")
    else:
        for sid, item in metadata_raw.items():
            try:
                if int(sid) <= 0 or not isinstance(item, dict) or not isinstance(item.get("name", ""), str) or not isinstance(item.get("tags", []), list) or not all(isinstance(t, str) for t in item.get("tags", [])):
                    raise ValueError("invalid metadata record")
                metadata[int(sid)] = item
            except (ValueError, TypeError) as exc:
                problem("invalid_metadata_record", source_id=sid, error=str(exc))

    records = {"proxy": defaultdict(list), "full": defaultdict(list)}
    raw_rows, archive_bytes, extracted_bytes = [], {}, {}
    malformed_ids = set()

    def add_record(catalog, member, payload):
        match = re.fullmatch(r"sound-(\d+)\.json", Path(member).name)
        sid = int(match[1]) if match else None
        raw_row = {
            "catalog": catalog,
            "source_sound_id": sid,
            "member_path": member,
            "annotator_source_id": Path(member).parent.name,
            "input_order": len(records[catalog].get(sid, [])),
            "sha256": hashlib.sha256(payload).hexdigest(),
            "raw_json": payload.decode("utf-8", errors="replace"),
            "parse_valid": False,
        }
        raw_rows.append(raw_row)
        try:
            sid = int(re.fullmatch(r"sound-(\d+)\.json", Path(member).name)[1])
            obj = json.loads(payload)
            if not isinstance(obj, dict) or not isinstance(obj.get("instrumentation", {}), dict):
                raise ValueError("annotation must be an object with instrumentation object")
            if any(k in obj and type(obj[k]) is not bool for k in ("discard", "well_cut", "defined_tempo")):
                raise ValueError("annotation flags must be boolean")
            if any(k in obj and obj[k] is not None and not isinstance(obj[k], str) for k in ("key", "mode")):
                raise ValueError("key/mode must be strings or null")
            if not isinstance(obj.get("genres", []), list) or not all(isinstance(g, str) for g in obj.get("genres", [])):
                raise ValueError("genres must be a list of strings")
            records[catalog][sid].append(obj)
            raw_row["raw_json"] = dumps(obj)
            raw_row["parse_valid"] = True
        except (ValueError, TypeError, AttributeError) as exc:
            match = re.search(r"sound-(\d+)", member)
            if match:
                malformed_ids.add(int(match[1]))
            problem("malformed_annotation", catalog=catalog, member=member, error=str(exc))

    annotation_zip = raw / "annotations.zip"
    fingerprint(annotation_zip)
    try:
        with zipfile.ZipFile(annotation_zip) as z:
            for name in z.namelist():
                if name.endswith(".json") and "sound-" in name:
                    payload = z.read(name)
                    if name in archive_bytes:
                        problem("duplicate_annotation_member", member=name)
                    archive_bytes[name] = payload
                    add_record("proxy", name, payload)
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        problem("invalid_annotation_archive", error=str(exc))
    annotation_dir = raw / "annotations"
    if not annotation_dir.is_dir():
        problem("missing_annotation_directory")
    # Preserve the exact order used by load_annotations_from_dir, log it in raw table.
    for path in annotation_dir.rglob("sound-*.json"):
        fingerprint(path)
        try:
            member = "annotations/" + path.relative_to(annotation_dir).as_posix()
            extracted_bytes[member] = path.read_bytes()
            add_record("full", member, extracted_bytes[member])
        except OSError as exc:
            problem("unreadable_annotation", path=str(path), error=str(exc))
    annotation_comparison = {
        "archive_only": sorted(archive_bytes.keys()-extracted_bytes.keys()),
        "extracted_only": sorted(extracted_bytes.keys()-archive_bytes.keys()),
        "different_bytes": sorted(k for k in archive_bytes.keys() & extracted_bytes.keys() if archive_bytes[k] != extracted_bytes[k]),
    }
    if any(annotation_comparison.values()):
        problem("annotation_archive_directory_difference", **annotation_comparison)
        for name in set(archive_bytes) ^ set(extracted_bytes) | set(annotation_comparison["different_bytes"]):
            match = re.search(r"sound-(\d+)", name)
            if match:
                malformed_ids.add(int(match[1]))

    audio_members = []
    audio_zip = raw / "full/FSL10K.zip"
    fingerprint(audio_zip)
    try:
        with zipfile.ZipFile(audio_zip) as z:
            for member in z.infolist():
                if member.filename.startswith("audio/wav/") and member.filename.endswith(".wav"):
                    match = re.match(r"([1-9]\d*)_", Path(member.filename).name)
                    if not match:
                        problem("invalid_audio_archive_id", member=member.filename)
                        continue
                    audio_members.append({
                        "source_sound_id": int(match[1]),
                        "member": member.filename,
                        "bytes": member.file_size,
                        "crc32": member.CRC,
                    })
    except (OSError, zipfile.BadZipFile) as exc:
        problem("invalid_audio_archive", error=str(exc))
    archive_ids = {m["source_sound_id"] for m in audio_members}
    if len(archive_ids) != len(audio_members):
        problem("duplicate_audio_archive_ids")
    consolidated = {}
    diagnostics = {}
    for catalog in records:
        consolidated[catalog], diagnostics[catalog] = {}, {}
        try:
            consolidated[catalog] = FsldDataLoader.consolidate_annotations(records[catalog])
        except (ValueError, TypeError, AttributeError):
            for sid, items in records[catalog].items():
                try:
                    consolidated[catalog].update(FsldDataLoader.consolidate_annotations({sid: items}))
                except (ValueError, TypeError, AttributeError) as exc:
                    malformed_ids.add(sid)
                    problem("consolidation_failure", catalog=catalog, source_sound_id=sid, error=str(exc))
        for sid, items in records[catalog].items():
            diagnostics[catalog][sid] = annotation_findings(items)

    crosswalk, provenance, changes, frames = [], [], [], {}
    catalog_summary = {}
    for catalog in ("proxy", "full"):
        stem = root / f"data/processed/fsld_{catalog}_catalog"
        pair = {}
        for suffix, reader in (("csv", pd.read_csv), ("parquet", pd.read_parquet)):
            path = stem.with_suffix("." + suffix)
            fingerprint(path)
            try:
                pair[suffix] = reader(path)
            except Exception as exc:
                problem("unreadable_catalog", catalog=catalog, format=suffix, error=str(exc))
        if not pair:
            continue
        if len(pair) == 2:
            a, b = pair["csv"], pair["parquet"]
            differences = []
            if list(a.columns) != list(b.columns) or len(a) != len(b):
                problem("catalog_pair_shape", catalog=catalog, csv_rows=len(a), parquet_rows=len(b), csv_columns=list(a), parquet_columns=list(b))
            for field in sorted(set(a) & set(b)):
                for i, (csv_value, parquet_value) in enumerate(zip(a[field].tolist(), b[field].tolist())):
                    if not equal(csv_value, parquet_value):
                        differences.append({"row": i, "field": field, "csv": clean(csv_value), "parquet": clean(parquet_value)})
            if differences:
                problem("catalog_pair_values", catalog=catalog, differences=differences)
        frame = pair.get("parquet", pair.get("csv")).copy()
        frames[catalog] = frame
        required = set(CatalogEntry.model_fields)
        if not required <= set(frame):
            problem("catalog_missing_columns", catalog=catalog, columns=sorted(required-set(frame)))
            continue
        for field in ("sample_id", "file_path"):
            if frame[field].isna().any() or frame[field].duplicated().any():
                problem("catalog_invalid_identity_column", catalog=catalog, field=field)
        ids, role_origins, exclusions = set(), Counter(), {f: Counter() for f in ("role", "bpm", "key")}
        for i, row in frame.iterrows():
            path_value = row.file_path
            sid = None
            if isinstance(path_value, str) and re.fullmatch(r"[1-9]\d*", Path(path_value).stem):
                sid = int(Path(path_value).stem)
                ids.add(sid)
            else:
                problem("invalid_catalog_source_id", catalog=catalog, row=int(i), path=clean(path_value))
            audio = root / path_value if isinstance(path_value, str) else root / "__missing__"
            safe = audio.resolve().is_relative_to(root)
            sha = fingerprint(audio) if safe and audio.is_file() and audio.stat().st_size > 0 else None
            if not sha:
                problem("missing_audio", catalog=catalog, row=int(i), path=clean(path_value))
            expected_id = sha if catalog == "proxy" else f"fsld_full_{sid}"
            traceable = sid is not None and sha is not None and row.sample_id == expected_id and sid in archive_ids and sid in metadata
            if row.sample_id != expected_id:
                problem("sample_id_mismatch", catalog=catalog, row=int(i), actual=clean(row.sample_id), expected=expected_id)
            crosswalk.append({
                "catalog": catalog,
                "row": int(i),
                "sample_id": row.sample_id,
                "source_sound_id": sid,
                "file_path": path_value,
                "sha256": sha,
                "traceable": traceable,
            })
            items = records[catalog].get(sid, [])
            diag = diagnostics[catalog].get(sid, annotation_findings([]))
            annot = consolidated[catalog].get(sid)
            active = annot.active_instruments if annot else []
            if active:
                roles = [ROLE_MAP[k] for k in active if k in ROLE_MAP]
                expected_role = (roles[0] if roles else active[0]) if catalog == "full" else row.role if row.role in roles else None
                origin = "annotation_mapping" if expected_role == row.role else "unexplained"
            else:
                inferred = inferred_role(metadata.get(sid, {})) if catalog == "full" else None
                expected_role = inferred or "other"
                origin = ("metadata_keyword_inference" if inferred else "fallback") if row.role == expected_role else "unexplained"
            role_origins[origin] += 1
            common = []
            if not sha:
                common.append("audio_unavailable")
            if not traceable:
                common.append("identity_untraceable")
            if not items:
                common.append("no_annotations")
            if sid in malformed_ids:
                common.append("annotation_structural_failure")
            if any(r.get("discard") is True for r in items):
                common.append("discard_annotation")
            if any(r.get("well_cut") is False for r in items):
                common.append("poorly_cut_annotation")
            corrected = diag["corrected_key"]
            # Correction only when the selected pair explains the existing key.
            replay_matches = equal(row.key_gt, diag["legacy_key"])
            if items and not replay_matches:
                problem("unexplained_catalog_key", catalog=catalog, row=int(i), actual=clean(row.key_gt), replay=diag["legacy_key"])
            if items and replay_matches and not equal(row.key_gt, corrected):
                changes.append({
                    "catalog": catalog,
                    "row": int(i),
                    "sample_id": row.sample_id,
                    "field": "key_gt",
                    "before": clean(row.key_gt) if not missing(row.key_gt) else None,
                    "after": corrected,
                })
                frame.at[i, "key_gt"] = corrected
            corrected_catalog_key = frame.at[i, "key_gt"]
            for field, actual, expected in (("role", row.role, ROLE_MAP.get(active[0]) if len(active) == 1 else None), ("bpm", row.bpm_gt, diag["parsed_bpms"][0] if items else None), ("key", corrected_catalog_key, diag["normalized_pairs"][0] if items else None)):
                reasons = common + diag[field+"_reasons"]
                if field == "role" and origin != "annotation_mapping":
                    reasons += [origin]
                if not equal(actual, expected):
                    reasons += ["catalog_annotation_mismatch"]
                reasons = sorted(set(reasons))
                exclusions[field].update(reasons)
                provenance.append({
                    "catalog": catalog,
                    "row": int(i),
                    "sample_id": row.sample_id,
                    "source_sound_id": sid,
                    "field": field,
                    "catalog_value": dumps(row[{"role": "role", "bpm": "bpm_gt", "key": "key_gt"}[field]]),
                    "corrected_value": dumps(actual),
                    "annotation_count": len(items),
                    "role_origin": origin if field == "role" else None,
                    "eligible": not reasons,
                    "exclusion_reasons_json": dumps(reasons),
                    "policy_version": POLICY_VERSION,
                    "diagnostics_json": dumps(diag),
                    "transformation": {"role": "threshold >= n/2; proxy sampler / full priority or keyword inference", "bpm": "positive values; upper-middle sorted; defined_tempo=any", "key": "independent first nonempty tonic/mode; strict formatting only"}[field],
                })
        local_paths = sorted((raw / catalog / "audio").glob("*.wav"))
        for path in local_paths:
            if not re.fullmatch(r"[1-9]\d*", path.stem):
                problem("invalid_local_audio_id", catalog=catalog, path=str(path.relative_to(root)))
        local_ids = {int(p.stem) for p in local_paths if p.stem.isdigit()}
        differences = {
            "catalog_without_metadata": sorted(ids-metadata.keys()),
            "catalog_without_annotation": sorted(ids-records[catalog].keys()),
            "catalog_not_in_archive": sorted(ids-archive_ids),
            "archive_not_in_catalog": sorted(archive_ids-ids),
            "catalog_without_local_audio_id": sorted(ids-local_ids),
            "local_audio_not_in_catalog": sorted(local_ids-ids),
        }
        if differences["catalog_not_in_archive"] or differences["catalog_without_local_audio_id"] or differences["local_audio_not_in_catalog"] or (catalog == "full" and differences["archive_not_in_catalog"]):
            problem("catalog_audio_set_difference", catalog=catalog, **differences)
        subset = [p for p in provenance if p["catalog"] == catalog]
        catalog_summary[catalog] = {
            "rows": len(frame),
            "unique_source_ids": len(ids),
            "audio_files": len(local_paths),
            "metadata_covered": len(ids & metadata.keys()),
            "annotation_covered": len(ids & records[catalog].keys()),
            "set_differences": differences,
            "role_origins": dict(role_origins),
            "missing_bpm": int(frame.bpm_gt.isna().sum()),
            "nonfinite_bpm": sum(not missing(v) and parse_bpm(v) is None for v in frame.bpm_gt),
            "missing_key_original": int(pair.get("parquet", pair.get("csv")).key_gt.isna().sum()),
            "missing_key_corrected": int(frame.key_gt.isna().sum()),
            "eligible": {f: sum(p["eligible"] for p in subset if p["field"] == f) for f in exclusions},
            "exclusion_reason_counts": {f: dict(c) for f,c in exclusions.items()},
            "corrections": sum(c["catalog"] == catalog for c in changes),
            "consolidation_diagnostics": {f: sum(bool(diagnostics[catalog].get(sid, {}).get(f)) for sid in ids) for f in ("tied_instruments", "tempo_any_not_all", "even_bpm_upper_middle", "mixed_key_mode_sources", "key_order_sensitive")},
            "annotation_count_distribution": dict(Counter(len(records[catalog].get(sid, [])) for sid in ids)),
            "invalid_raw_bpm_records": sum(parse_bpm(r.get("bpm")) is None for sid in ids for r in records[catalog].get(sid, [])),
            "invalid_raw_key_pair_records": sum(format_key_scale(r.get("key"), r.get("mode")) is None for sid in ids for r in records[catalog].get(sid, [])),
            "multi_instrument_rows": sum(len(diagnostics[catalog].get(sid, {}).get("active_instruments", [])) > 1 for sid in ids),
        }
        for suffix in ("csv", "parquet"):
            # Preserve each original representation's unrelated values even on mismatch.
            if suffix not in pair:
                continue
            exported = pair[suffix].copy()
            for change in changes:
                if change["catalog"] == catalog and change["row"] < len(exported) and equal(exported.at[change["row"], "sample_id"], change["sample_id"]) and equal(exported.at[change["row"], "key_gt"], change["before"]):
                    exported.at[change["row"], "key_gt"] = change["after"]
            dest = output_dir / f"fsld_{catalog}_catalog.corrected.{suffix}"
            if suffix == "csv":
                exported.to_csv(dest, index=False)
            else:
                exported.to_parquet(dest, index=False)

    by_hash, by_sid = defaultdict(list), defaultdict(list)
    for row in crosswalk:
        if row["sha256"]:
            by_hash[row["sha256"]].append(row)
        if row["source_sound_id"] is not None:
            by_sid[row["source_sound_id"]].append(row)
    duplicate_groups = [{"sha256": sha, "members": rows} for sha, rows in sorted(by_hash.items()) if len(rows) > 1]
    overlaps = []
    original_values = {(p["catalog"], p["row"], p["field"]): p["catalog_value"] for p in provenance}
    for sid, rows in sorted(by_sid.items()):
        if {r["catalog"] for r in rows} == {"proxy", "full"}:
            a = next(r for r in rows if r["catalog"] == "proxy")
            b = next(r for r in rows if r["catalog"] == "full")
            mismatches = []
            values = {}
            for f in ("role", "bpm_gt", "key_gt"):
                # Original catalog labels, before corrections.
                vals = [original_values[(r["catalog"], r["row"], {"role":"role", "bpm_gt":"bpm", "key_gt":"key"}[f])] for r in (a,b)]
                if vals[0] != vals[1]:
                    mismatches.append(f)
                    values[f] = {"proxy": vals[0], "full": vals[1]}
            hash_match = bool(a["sha256"]) and a["sha256"] == b["sha256"]
            overlaps.append({
                "source_sound_id": sid,
                "hash_match": hash_match,
                "label_mismatches": mismatches,
                "mismatched_values": values,
            })
            if not hash_match:
                problem("proxy_full_hash_mismatch", source_sound_id=sid)
                for identity in rows:
                    identity["traceable"] = False
                for p in provenance:
                    if p["source_sound_id"] == sid:
                        reasons = sorted(set(json.loads(p["exclusion_reasons_json"]) + ["proxy_full_hash_mismatch"]))
                        p["exclusion_reasons_json"] = dumps(reasons)
                        p["eligible"] = False
    # Recompute after cross-catalog identity checks so summary and tables agree.
    for catalog, counts in catalog_summary.items():
        subset = [p for p in provenance if p["catalog"] == catalog]
        for field in ("role", "bpm", "key"):
            fields = [p for p in subset if p["field"] == field]
            counts["eligible"][field] = sum(p["eligible"] for p in fields)
            counts["exclusion_reason_counts"][field] = dict(Counter(reason for p in fields for reason in json.loads(p["exclusion_reasons_json"])))
            # Label differences are reported limitations of selection/order, not structural.
    def git(*args):
        result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        return result.stdout.strip() if result.returncode == 0 else None
    summary = {
        "audit_version": AUDIT_VERSION,
        "policy_version": POLICY_VERSION,
        "structural_failure_count": len(exceptions),
        "catalogs": catalog_summary,
        "sources": {
            "metadata_ids": len(metadata),
            "archive_audio_members": len(audio_members),
            "archive_audio_unique_ids": len(archive_ids),
            "archive_annotation_records": len(archive_bytes),
            "extracted_annotation_records": len(extracted_bytes),
            "annotated_ids": {c:len(r) for c,r in records.items()},
            "annotation_comparison": annotation_comparison,
            "metadata_without_archive_audio": sorted(metadata.keys()-archive_ids),
            "annotations_without_archive_audio": sorted(set(records["proxy"])-archive_ids),
        },
        "duplicate_byte_groups": duplicate_groups,
        "within_catalog_duplicate_groups": {c: sum(sum(r["catalog"] == c for r in g["members"]) > 1 for g in duplicate_groups) for c in ("proxy", "full")},
        "proxy_full_overlap": overlaps,
        "historical_count": {
            "historical": 9455,
            "observed_archive_members": len(audio_members),
            "origin": "Zenodo record 3967852 description and Ramires et al. 2020 report 9,455; the 31-file difference from the distributed archive remains unexplained",
            "source_urls": ["https://zenodo.org/records/3967852", "https://arxiv.org/html/2008.11507v2"],
            "status": "TODO: explain discrepancy",
        },
        "limitations": [
            "Agreement is annotation-based, not independently validated musical correctness.",
            "Byte duplicates do not establish perceptual or decoded-audio equivalence.",
            "Voting, upper-middle BPM, any-tempo, independent key/mode selection and role priorities remain unchanged.",
            "Proxy valid-loop selection differs from full-library inclusion; chords-to-keys is a broad role mapping.",
            "Eligibility refers to corrected catalog values; original values remain in field provenance.",
            "Six source instrument flags must be complete booleans; optional other is retained and excludes roles if nonboolean. Absent other is not inferred to be a missing source flag.",
        ],
    }
    for source_path in ("src/musa/data/audit.py", "src/musa/data/catalog.py", "src/musa/data/fsld_loader.py", "src/musa/data/sampler.py", "src/musa/data/pipeline.py", "src/musa/data/schemas.py", "src/musa/core/config.py", "scripts/audit_fsld_catalogs.py", "pyproject.toml"):
        if (root/source_path).is_file():
            fingerprint(root/source_path)
    input_manifest = {
        "audit_version": AUDIT_VERSION,
        "policy_version": POLICY_VERSION,
        "policy": {
            "required_instrument_flags": REQUIRED_INSTRUMENTS,
            "optional_instrument_flag": "other",
            "role_mapping": ROLE_MAP,
            "bpm_tolerance": 0,
            "minimum_annotations": 1,
            "canonical_catalog_format": "parquet when available",
            "key_eligibility_values": "corrected catalog",
        },
        "git_revision": git("rev-parse", "HEAD"),
        "git_status": git("status", "--porcelain"),
        "git_dirty": bool(git("status", "--porcelain")),
        "python": platform.python_version(),
        "packages": {p: version(p) for p in ("pandas", "pyarrow", "pydantic", "musa")},
        "inputs": sorted(manifest, key=lambda r:r["path"]),
    }
    for name, obj in (("summary.json", summary), ("input_manifest.json", input_manifest), ("exceptions.json", sorted(exceptions, key=dumps)), ("audio_archive_members.json", sorted(audio_members, key=lambda r:r["member"])), ("field_changes.json", changes)):
        (output_dir/name).write_text(json.dumps(clean(obj), sort_keys=True, indent=2, allow_nan=False)+"\n")
    for name, rows, columns in (("identity_crosswalk", crosswalk, ["catalog","row","sample_id","source_sound_id","file_path","sha256","traceable"]), ("field_provenance", provenance, ["catalog","row","sample_id","field","eligible"]), ("raw_annotations", raw_rows, ["catalog","source_sound_id","member_path","annotator_source_id","input_order","raw_json"]), ("field_changes", changes, ["catalog","row","sample_id","field","before","after"])):
        table = pd.DataFrame(rows) if rows else pd.DataFrame(columns=columns)
        table.to_parquet(output_dir/(name+".parquet"), index=False)
    eligibility_columns = ["catalog", "row", "sample_id", "source_sound_id", "field", "annotation_count", "eligible", "exclusion_reasons_json", "policy_version"]
    pd.DataFrame(provenance).reindex(columns=eligibility_columns).to_parquet(output_dir/"field_eligibility.parquet", index=False)
    (output_dir/"run.json").write_text(dumps({
        "started_at_utc": started_at,
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "root": str(root),
        "output_dir": str(output_dir),
    })+"\n")
    return 1 if exceptions else 0
