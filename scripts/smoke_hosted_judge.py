#!/usr/bin/env python3
"""Bounded development hosted smoke, gated by reviewed zero-charge evidence."""
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.judging.configuration import build_config
from musa.judging.contracts import ExecutionInput, JudgeCandidate, JudgeQuery, JudgeRequest
from musa.judging.hosted import GeminiAdapter
from musa.judging.protocol import load_protocol, sha256_file
from musa.judging.runner import Runner, atomic_json, prepare_audio


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pool', type=Path, required=True)
    parser.add_argument('--protocol-dir', type=Path, default=Path('benchmarks/judges/v1.2'))
    parser.add_argument('--evidence', type=Path, help='Explicit model-bound private evidence; overrides environment path')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    evidence = (args.evidence or Path(os.environ['MUSA_ZERO_CHARGE_EVIDENCE_PATH'])).expanduser().resolve()
    config = build_config('hosted_audio', args.protocol_dir, device='cpu')
    config.environment.update(provider_project_id=os.environ['GOOGLE_CLOUD_PROJECT'],
        zero_charge_evidence_path=str(evidence), zero_charge_evidence_sha256=sha256_file(evidence))
    adapter = GeminiAdapter()
    if not os.environ.get('GEMINI_API_KEY') or adapter._evidence(config) is None:
        parser.error('credentials or matching reviewed zero-charge evidence unavailable')
    protocol = load_protocol(args.protocol_dir)
    pool = json.loads(args.pool.read_text())
    query_id = protocol['splits']['development'][0]
    candidates = sorted((c for c in pool['candidates']
        if c['split'] == 'development' and c['query_id'] == query_id), key=lambda c: c['candidate_id'])
    if len(candidates) < 2:
        parser.error('development smoke requires two eligible candidates')
    results = []
    runner = Runner(args.output / 'runs')
    for mode, count in [('pointwise', 1), ('pairwise', 2)]:
        chosen = candidates[:count]
        if any(c['query'] != chosen[0]['query'] for c in chosen):
            raise ValueError('pairwise query mismatch')
        request = JudgeRequest(request_id='development-smoke-' + mode,
            presentation_id='smoke-' + mode, family='hosted_audio', mode=mode,
            query=JudgeQuery.model_validate(chosen[0]['query']),
            candidates=[JudgeCandidate(candidate_id=c['candidate_id']) for c in chosen])
        assets = [prepare_audio(c['candidate_id'], args.pool.parent / c['audio_ref'],
            c['audio_sha256'], args.output / 'processed') for c in chosen]
        execution = ExecutionInput(request=request, audio_assets=assets)
        manifest = runner.run(execution, config, adapter)
        assert runner.run(execution, config, adapter) == manifest, 'resume changed terminal manifest'
        last = manifest.attempts[-1]
        result = dict(resume_unchanged=True, mode=mode, state=manifest.state, cache_key=manifest.cache_key,
            attempt_count=len(manifest.attempts), error_code=last.error.code if last.error else None,
            latency_seconds=last.latency_seconds, usage=last.usage,
            manifest_sha256=sha256_file(args.output / 'runs' / f'{manifest.cache_key}.json'))
        results.append(result)
        print(json.dumps(result), flush=True)
        # Stop after a failed request rather than repeat an account/access failure.
        if manifest.state != 'complete':
            break
    atomic_json(args.output / 'receipt.json', dict(split='development',
        pool_sha256=sha256_file(args.pool), config=config.model_dump(mode='json'), results=results))
    return 0 if len(results) == 2 and all(r['state'] == 'complete' for r in results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
