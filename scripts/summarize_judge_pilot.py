#!/usr/bin/env python3
"""Recompute pilot gates from preserved plans and terminal manifests."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from musa.judging.contracts import RunConfig
from musa.judging.runner import atomic_json
from musa.judging.study import summarize, make_receipt
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--plan', type=Path, required=True)
p.add_argument('--config', type=Path, required=True)
p.add_argument('--output-dir', type=Path, required=True)
p.add_argument('--summary', type=Path, required=True)
p.add_argument('--receipt', type=Path, required=True)
a = p.parse_args()
config = RunConfig.model_validate_json(a.config.read_text())
summary = summarize(json.loads(a.plan.read_text()), config, a.output_dir)
atomic_json(a.summary, summary)
atomic_json(a.receipt, make_receipt(summary, a.plan, config, a.output_dir))
print(json.dumps({'decision': summary['decision'], 'metrics': summary['metrics'], 'missing': len(summary['missing'])}))
