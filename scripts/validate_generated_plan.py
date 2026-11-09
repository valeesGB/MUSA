#!/usr/bin/env python3
"""Check the TASK-028 frozen attempt inventory without running generation."""
import json
from pathlib import Path
from musa.generated.plan import validate

if __name__ == '__main__':
    print(json.dumps(validate(Path(__file__).resolve().parents[1]/'benchmarks/generated-v1/attempt-plan.json'), indent=2))
