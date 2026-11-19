"""Generate or audit the local RM-006 corpus. WAV files stay in the local bundle."""

import argparse
import json
from pathlib import Path

from musa.generated.instrument_effect import load_protocol
from musa.generated.instrument_effect_corpus import EffectAttempt, EffectLedger, audit, read_ledger
from musa.generated.models import Generator
from musa.generated.runner import durable, writer
from musa.retrieval.contracts.artifacts import file_hash
from scripts.generate_instrument_pilot import REPO, run_frozen, verify_audio


def audit_audio(root, ledger):
    provenance = Generator.model_validate_json((root / "generator.json").read_bytes())
    provenance.environment.verify(root)
    if provenance.configuration_sha256 != ledger.configuration_sha256:
        raise ValueError("ledger and generator provenance disagree")
    failures = []
    for row in ledger.attempts:
        if row.clip:
            try:
                verify_audio(root, row.clip)
            except (ValueError, OSError, RuntimeError):
                failures.append(row.request.attempt_id)
    return audit(ledger, root / "ledger.json", failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--snapshot", type=Path, help="Run generation using the pinned local checkpoint.")
    parser.add_argument("--write-audit", action="store_true", help="Save audit.json with the local ledger.")
    args = parser.parse_args()
    root = args.root.resolve()
    frozen = load_protocol(REPO)
    digest, _, plan, _ = frozen

    def read():
        return read_ledger(root / "ledger.json", digest, plan)

    if args.snapshot:
        def verify_resume(bundle, ledger):
            result = audit_audio(bundle, ledger)
            if result["gate_findings"]["hash_failures"]:
                raise ValueError("audio integrity verification failed; audit the existing bundle")
            return result

        result = run_frozen(root, args.snapshot, frozen, EffectAttempt, EffectLedger, read, verify_resume)
    else:
        with writer(root):
            result = audit_audio(root, read())
    if args.write_audit:
        with writer(root):
            if result["ledger_sha256"] != file_hash(root / "ledger.json"):
                raise ValueError("ledger changed during audit publication")
            durable(root / "audit.json", (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result["eligible_for_scoring"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
