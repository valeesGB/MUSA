"""Export the frozen RM-005 assessor feasibility disposition per usable clip."""

import argparse
import json
from pathlib import Path

from musa.generated.instrument import PILOT, PROTOCOLS, Assessment, load_ledger, load_protocol
from musa.generated.runner import durable, writer
from musa.retrieval.contracts.artifacts import file_hash
from scripts.generate_instrument_pilot import REPO, verify



def report(root, *, verify_files=True, protocol=PILOT):
    digest, settings, _, _ = load_protocol(REPO, protocol)
    ledger = load_ledger(root, REPO, protocol)
    if any(row.state in ("scheduled", "running") for row in ledger.attempts):
        raise ValueError("generation inventory is incomplete")
    if verify_files:
        verify(root, ledger)
    if settings["assessment"]["state"] != "unsupported":
        raise ValueError("unsupported-only exporter requires the v1 reference disposition")
    rows = [
        Assessment(candidate_id=row.clip.candidate_id, audio_sha256=row.clip.file.sha256)
        for row in ledger.attempts if row.clip
    ]
    gates = {
        target["id"]: {"state": "unsupported", "reason": "no_eligible_reference_manifest",
                       "reference_clips": 0, "precision": None, "recall": None,
                       "judged_pilot_clips": 0}
        for target in settings["targets"]
    }
    return {"version": 1, "protocol_sha256": digest,
            "ledger_sha256": file_hash(root / "ledger.json"), "gates": gates,
            "judged_clips": 0, "usable_clips": len(rows),
            "assessments": [row.model_dump() for row in rows]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--protocol", choices=PROTOCOLS, default=PILOT)
    args = parser.parse_args()
    with writer(args.root):
        evidence = report(args.root, protocol=args.protocol)
        data = json.dumps(evidence, indent=2, sort_keys=True) + "\n"
        durable(args.root / "assessment.json", data.encode())
    print(f"Wrote unsupported dispositions for {evidence['usable_clips']} clips")


if __name__ == "__main__":
    main()
