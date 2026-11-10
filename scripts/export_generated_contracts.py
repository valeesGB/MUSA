#!/usr/bin/env python3
"""Reproduce generated inventory JSON Schemas (no generation or labeling)."""
import json
from pathlib import Path
from musa.generated import Inventory
from musa.generated.inventory import Envelope

if __name__ == '__main__':
    destination = Path('schemas')
    destination.mkdir(exist_ok=True)
    for name, model in [('generated-inventory-v1', Inventory), ('generated-envelope-v1', Envelope)]:
        (destination/f'{name}.json').write_text(json.dumps(model.model_json_schema(), indent=2) + '\n')
