#!/usr/bin/env python3
"""Prepare the complete frozen pilot without judge inference."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.judging.contracts import RunConfig
from musa.judging.configuration import validate_runtime_config
from musa.judging.runner import atomic_json
from musa.judging.study import prepare_pilot

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--pool-dir', type=Path, required=True)
p.add_argument('--protocol', type=Path, default=Path('benchmarks/judges/v1.2'))
p.add_argument('--config', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--captions', type=Path)
p.add_argument('--device', default='cuda:0')
a = p.parse_args()
config = RunConfig.model_validate_json(a.config.read_text())
validate_runtime_config(config, a.protocol, device=a.device)
plan = prepare_pilot(a.pool_dir, a.protocol, config, a.output.parent,
    json.loads(a.captions.read_text()) if a.captions else None)
if a.output.exists() and json.loads(a.output.read_text()) != plan:
    raise ValueError('refusing to overwrite a different frozen plan')
atomic_json(a.output, plan)
print(json.dumps({'plan': str(a.output), 'sha256': plan['sha256'], 'items': len(plan['items'])}))
