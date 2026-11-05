# Tests

Unit tests and schema integrity checks for MUSA.

## Running Tests

Run the test suite using `pytest`:

```bash
pytest tests
```

Or using `uv`:

```bash
uv run pytest tests
```

## Coverage

* `tests/test_schemas.py`: validates Pydantic schemas, BPM string parsing, validity checks, and catalog structure.
* `tests/test_sampler.py`: validates stratified sampling quotas, role balance, and deterministic seed behavior.
* `tests/test_zenodo_client.py`: validates ZIP central directory byte parsing and ZIP64 compatibility on synthesized archives.
