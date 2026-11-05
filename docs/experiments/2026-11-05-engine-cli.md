# Engine and structured JSON CLI verification

## State

Recorded observations, 2026-11-05. TASK-009 implementation on
`issue-9-engine-cli`, based on verified dense/filter/fusion changes (PRs #20/#18/#21).
No semantic-quality or benchmark-performance claim.

## Question and inputs

Does strict retrieval produce valid, reproducible responses through Python and
CLI, including empty requests and actionable input/artifact failures?

Inputs: immutable 400-loop bundle `/tmp/musa-issue-6-proxy-v1`, original audio
root `/home/giacolees/Projects/musa`, pinned checkpoint in
`data/models/clap/music_audioset_epoch_15_esc_90.14.pt`. See
[dense extraction](2026-11-05-dense-retrieval.md) for hashes and frozen configuration.
Optional descriptor-load check used all 400 rows from
`data/processed/acoustic_descriptors/proxy-run-1/descriptors.manifest.json`,
with `descriptor_input_root=data/processed/retrieval_contracts`.

## Commands and environment

Python 3.12; normal project environment for tests; pinned CLAP environment
`/home/giacolees/.cache/musa-clap-venv/bin/python` for CPU text. No source data
was written. From the issue worktree:

```sh
PYTHONPATH=src /home/giacolees/Projects/musa/.venv/bin/python -m pytest tests -q
PYTHONPATH=src /home/giacolees/.cache/musa-clap-venv/bin/python \
  scripts/validate_engine_cli.py \
  --bundle /tmp/musa-issue-6-proxy-v1 \
  --audio-root /home/giacolees/Projects/musa \
  --checkpoint /home/giacolees/Projects/musa/data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output-dir /tmp/musa-issue-9-verified
```

The validation command saves query/Response JSON, a fresh CLI Response and
stderr, verifies exact Python/CLI equality and repeat responses, and writes
`summary.json`. Outputs are local generated evidence, not source artifacts.

## Observations

- 161 tests pass, with one known short-waveform librosa warning. New engine tests
  exercise actual portable synthetic artifacts, stdin subprocess CLI equality,
  JSON contract round trips, final top_k, dense ablation, empty/missing descriptor
  diagnostics, missing/bad query, checkpoint, encoder compatibility, audio and
  artifact failures. Existing fusion tests verify complete eligible ranking and
  missing embedding coverage errors; no branch top_k is introduced.
- Real CPU text `warm analog bass loop` returns, in order:
  `fsld:399087`, `fsld:414548`, `fsld:242482`, `fsld:194820`, `fsld:220602`.
- With role bass and target 120 BPM ±4%, it returns `fsld:399087`, `fsld:45984`,
  `fsld:231476`, `fsld:189945`, `fsld:413382`. Candidate count is 400;
  independent diagnostics report role 100 passed/300 failed and tempo
  95 passed/305 failed. Every returned observation passes both constraints.
- Bass with target 99999 BPM and zero tolerance returns no results. Independent
  role counts remain 100/300, tempo counts are 0 passed/400 failed; no relaxation.
- Python repeat responses and a fresh-process constrained CLI response agree
  exactly and validate as Response. Stdout contains only Response JSON despite
  third-party model initialization chatter.
- Loading the existing optional descriptor manifest validates all 400 rows;
  constrained retrieval succeeds using those rows.

## Limits

Checks establish interface consistency, deterministic ranking and constraint
compliance against declared artifacts. They do not validate annotation truth,
perceived stylistic relevance or benchmark effectiveness. Audio existence and path
containment are checked at retrieval; full audio hash verification belongs to
artifact preparation. Precomputed query-vector encoder identity is caller-owned.
Initialization/encoding/ranking latency is not measured by this verification.

## Related records

[TASK-009](../tasks/TASK-009-engine-cli.md), [API design](../design/engine-cli-v1.md),
[contracts](../design/retrieval-contracts-v1.md), [root examples](../../README.md).
