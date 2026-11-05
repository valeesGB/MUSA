#!/usr/bin/env python3
"""Repeat the three real-bundle examples and compare Python with a fresh CLI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from musa.retrieval import Query, Response, RetrievalEngine
from musa.retrieval.clap import ClapEncoder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--audio-root', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    engine = RetrievalEngine(args.bundle, args.audio_root, encoder=ClapEncoder(args.checkpoint))
    queries = {'semantic': Query(text='warm analog bass loop'),
        'constrained': Query(text='warm analog bass loop', role='bass', bpm={'target':120,'tolerance':.04}),
        'impossible': Query(role='bass', bpm={'target':99999,'tolerance':0})}
    summary = {}
    for name, query in queries.items():
        (args.output_dir/f'{name}.query.json').write_text(query.model_dump_json(indent=2))
        response = engine.retrieve(query)
        assert response == engine.retrieve(query)
        assert Response.model_validate_json(response.model_dump_json()) == response
        (args.output_dir/f'{name}.response.json').write_text(response.model_dump_json(indent=2))
        summary[name] = dict(ids=[r.sample_id for r in response.results],
            candidate_count=response.candidate_count, diagnostics=[d.model_dump() for d in response.diagnostics])
    run = subprocess.run([sys.executable, str(Path(__file__).with_name('retrieve.py')),
        '--bundle', str(args.bundle), '--audio-root', str(args.audio_root),
        '--checkpoint', str(args.checkpoint), '--query', str(args.output_dir/'constrained.query.json')],
        text=True, capture_output=True)
    (args.output_dir/'cli.stderr').write_text(run.stderr)
    run.check_returncode()
    (args.output_dir/'constrained.cli.json').write_text(run.stdout)
    assert Response.model_validate_json(run.stdout) == Response.model_validate_json(
        (args.output_dir/'constrained.response.json').read_text())
    summary['python_cli_exact_equality'] = True
    (args.output_dir/'summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
