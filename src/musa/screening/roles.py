"""Sum native multilabel instrument scores into explicit MUSA role proxies.

A sum may exceed one: overlapping sigmoid labels are not disjoint subclasses.
No normalization, clipping, thresholding or validated role inference is implied.
"""
from __future__ import annotations

import hashlib
from importlib.resources import files
import json
import math
from numbers import Real
from pathlib import Path
from typing import Any, Mapping, Sequence

MUSA_ROLES = ("bass", "drums", "keys", "lead", "vocal", "fx", "other")


def _validated_mapping(mapping: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(mapping, Mapping) or set(mapping) != {"version", "model", "semantics", "roles"}:
        raise ValueError("mapping needs exactly version, model, semantics and roles")
    for name in ("version", "model", "semantics"):
        if not isinstance(mapping[name], str) or not mapping[name].strip():
            raise ValueError(f"mapping {name} must be nonblank text")
    roles = mapping["roles"]
    if not isinstance(roles, Mapping) or set(roles) != set(MUSA_ROLES):
        raise ValueError("mapping must explicitly declare every MUSA role")
    validated = {}
    for role in MUSA_ROLES:
        labels = roles[role]
        if not isinstance(labels, (list, tuple)) or any(
            not isinstance(label, str) or not label.strip() for label in labels
        ):
            raise ValueError(f"invalid label list for {role}")
        if len(labels) != len(set(labels)):
            raise ValueError(f"duplicate subclass within {role}")
        # Cross-role overlap is allowed only when explicitly present in the mapping.
        validated[role] = list(labels)
    return dict(version=mapping["version"], model=mapping["model"],
                semantics=mapping["semantics"], roles=validated)


def load_role_mapping(path: Path | str | None = None) -> dict[str, Any]:
    content = (Path(path).read_text() if path is not None else
               files("musa.screening").joinpath("essentia_roles_v1.json").read_text())
    return _validated_mapping(json.loads(content))


def role_mapping_hash(mapping: Mapping[str, Any]) -> str:
    content = json.dumps(_validated_mapping(mapping), sort_keys=True,
                         separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(content.encode()).hexdigest()


def aggregate_role_scores(
    vocabulary: Sequence[str],
    scores: Sequence[float] | None,
    *,
    mapping: Mapping[str, Any] | None = None,
    error: str | None = None,
) -> dict[str, Any]:
    """Return raw sums, subclass contributions and unmapped native scores.

    Match by label, never by a fixed position. Every mapped label must exist;
    missing labels are errors, not zero evidence. Native failures propagate as
    null roles. Empty groups are unsupported (null), even on successful input.
    """
    config = _validated_mapping(mapping) if mapping is not None else load_role_mapping()
    labels = list(vocabulary)
    if any(not isinstance(label, str) or not label.strip() for label in labels):
        raise ValueError("vocabulary labels must be nonblank strings")
    if len(labels) != len(set(labels)):
        raise ValueError("duplicate native vocabulary labels")
    required = {label for group in config["roles"].values() for label in group}
    missing = required - set(labels)
    if missing:
        raise ValueError(f"missing mapped native labels: {sorted(missing)}")
    if error is not None and (not isinstance(error, str) or not error.strip()):
        raise ValueError("native error must be nonblank text or null")
    if (scores is None) != (error is not None):
        raise ValueError("native failure requires null scores and a nonblank error")
    values: dict[str, float | None]
    if scores is None:
        values = dict.fromkeys(labels)
    else:
        if len(scores) != len(labels):
            raise ValueError("native score/vocabulary length mismatch")
        if any(isinstance(score, bool) or not isinstance(score, Real) or
               not 0 <= score <= 1 or not math.isfinite(score) for score in scores):
            raise ValueError("native scores must be finite real values in [0, 1]")
        values = {label: float(score) for label, score in zip(labels, scores)}
    contributions = {
        role: {label: values[label] for label in config["roles"][role]}
        for role in MUSA_ROLES
    }
    role_scores = {
        role: math.fsum(group.values()) if group and error is None else None
        for role, group in contributions.items()
    }
    return dict(mapping_version=config["version"], mapping_sha256=role_mapping_hash(config),
        score_semantics="unnormalized_multilabel_score_sum",
        validated_for_musa_roles=False, error=error, role_scores=role_scores,
        contributions=contributions,
        unmapped_scores={label: values[label] for label in labels if label not in required})
