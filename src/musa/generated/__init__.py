"""Standalone generated dataset contracts; no production ingestion or inference."""
from .artifacts import Manifest, load_bundle
from .models import (
    Request, Generator, Event, Attempt, Audio, GeneratedDescriptors,
    GeneratedPrediction, Annotation, Review, FieldLabel, RecordAdapter,
)

__all__ = ['Manifest', 'load_bundle', 'Request', 'Generator', 'Event', 'Attempt',
           'Audio', 'GeneratedDescriptors', 'GeneratedPrediction', 'Annotation',
           'Review', 'FieldLabel', 'RecordAdapter']

from .inventory_models import Inventory
from .inventory import export_inventory, load_inventory, validate_inventory

__all__ += ["Inventory", "export_inventory", "load_inventory", "validate_inventory"]
