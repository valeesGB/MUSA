"""Collect saved execution receipts without inference or changes to source bundles."""
import argparse
import json
from pathlib import Path

from musa.generated.artifacts import load_bundle
from musa.retrieval.contracts import file_hash
from scripts.report_prompt_coherence import outside, write_json


def last_report(path):
    for line in reversed(path.read_text().splitlines()):
        if line.startswith('{'):
            return json.loads(line)
    raise ValueError(f'missing execution report: {path}')


def record(bundle, original_execution):
    manifest, records=load_bundle(bundle/'manifest.json')
    generation=last_report(bundle/'generation.log')
    replay=last_report(bundle/'replay.log')
    if replay['generator_calls'] != 0:
        raise ValueError('generation replay made calls')
    ref=generation['runtime_observations']
    observations_path=bundle/ref['path']
    if file_hash(observations_path)!=ref['sha256']:raise ValueError('runtime receipt hash mismatch')
    observations=json.loads(observations_path.read_bytes())
    attempts=[r for r in records.values() if r.kind=='attempt']
    events=[r for r in records.values() if r.kind=='event']
    times=[r.occurred_at for r in events]
    if len(observations)!=sum(a.state=='usable' for a in attempts):
        raise ValueError('runtime observation coverage mismatch')
    return dict(schema_version='musa-expanded-execution-1',collection_id=manifest.collection_id,
        manifest_sha256=file_hash(bundle/'manifest.json'),generation=generation,generation_replay=replay,
        runtime_observations=observations,inference_seconds=sum(r['seconds'] for r in observations),
        event_span_seconds=(max(times)-min(times)).total_seconds(),
        first_event=min(times).isoformat(),last_event=max(times).isoformat(),
        audio_bytes=sum((bundle/r.file.path).stat().st_size for r in records.values() if r.kind=='audio'),
        original_execution=json.loads(original_execution.read_bytes()),
        original_execution_sha256=file_hash(original_execution))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bundle',type=Path,required=True)
    p.add_argument('--original-execution',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();outside(args.bundle,args.output)
    result=record(args.bundle,args.original_execution)
    args.output.parent.mkdir(parents=True,exist_ok=True);write_json(args.output,result)
    print(json.dumps({k:result[k] for k in ('inference_seconds','event_span_seconds','audio_bytes')}))

if __name__=='__main__':main()
