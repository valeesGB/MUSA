#!/usr/bin/env python3
"""Initialize, execute a bounded budget, or verify/resume a generated bundle."""
import argparse
import json
from pathlib import Path

from musa.generated.runner import initialize, execute, verify_pcm, writer, object_file
from musa.generated.artifacts import load_bundle
from musa.generated.stable_audio import prepare, StableAudio


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    init.add_argument('bundle', type=Path)
    init.add_argument('--collection-id', required=True)
    init.add_argument('--expansion', action='store_true')
    init.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    run = commands.add_parser('run')
    run.add_argument('bundle', type=Path)
    run.add_argument('--snapshot', required=True, type=Path)
    run.add_argument('--limit', required=True, type=int)
    run.add_argument('--attempt-ids', nargs='+', help='Optional scheduled subset, for diagnostics')
    verify = commands.add_parser('verify')
    verify.add_argument('bundle', type=Path)
    args = parser.parse_args()
    if args.command == 'init':
        initialize(args.bundle, args.repo, args.collection_id, expansion=args.expansion)
        print(json.dumps({'scheduled': 144 if args.expansion else 48}))
    elif args.command == 'verify':
        with writer(args.bundle):
            _, records = load_bundle(args.bundle / 'manifest.json')
            verify_pcm(args.bundle, records)
        print(json.dumps({'valid': True, 'records': len(records)}))
    else:
        if args.limit < 0:
            parser.error('--limit must be nonnegative')
        # Preflight before recording any running attempt; blocked access consumes no budget.
        with writer(args.bundle):
            generator = prepare(args.bundle, args.snapshot)
        adapter = StableAudio(args.snapshot, args.bundle)
        report = execute(args.bundle, generator, adapter, args.limit, attempt_ids=args.attempt_ids)
        with writer(args.bundle):
            ref = object_file(args.bundle, json.dumps(adapter.observations).encode(), '.json')
        print(json.dumps({**report, 'runtime_observations': ref.model_dump()}))


if __name__ == '__main__':
    main()
