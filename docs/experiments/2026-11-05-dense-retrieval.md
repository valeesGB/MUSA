# Proxy dense extraction and portable CPU retrieval

## State

Recorded observations; TASK-006 acceptance met. No semantic-quality measurement.

## Updated

2026-11-05.

## Related records

[TASK-006](../tasks/TASK-006-dense-retrieval.md), [design](../design/dense-retrieval-v1.md),
[encoder acceptance](2026-11-05-clap-gpu-validation.md), [evidence](artifacts/dense/evidence.json),
[ordered embedding manifest](artifacts/dense/audio.manifest.json), [CPU query](artifacts/dense/cpu-query.json).

## Question, inputs and environment

Can all 400 audited proxy loops be extracted with frozen CLAP on cuda:0,
resumed and queried from a copied artifact on CPU with deterministic exact search?

Worktree `/tmp/musa-issue-6`, base `259e46c`, working changes whose executable
source hashes are in evidence.json. Isolated interpreter
`/home/giacolees/.cache/musa-clap-venv/bin/python`, frozen `requirements/clap.lock`;
encoder.json in the numerical bundle records actual packages/device/tokenizer.
Read-only inputs come from `/home/giacolees/Projects/musa`: audited catalogs under
`data/processed/fsld_audit`, original proxy audio and verified pinned checkpoint
`data/models/clap/music_audioset_epoch_15_esc_90.14.pt`. Source data were unchanged.
Use `PYTHONPATH=/tmp/musa-issue-6/src` to override the root editable installation.

## Commands

From `/tmp/musa-issue-6`, using the isolated interpreter as `python`:

```sh
python scripts/extract_embeddings.py \
  --checkpoint /home/giacolees/Projects/musa/data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --audit-root /home/giacolees/Projects/musa/data/processed/fsld_audit \
  --audio-root /home/giacolees/Projects/musa \
  --output-dir /tmp/musa-issue-6-proxy-v1 --device cuda:0 --max-new 7
# Repeat without --max-new 7 to resume, then repeat once more for full cache reuse.
cp -a /tmp/musa-issue-6-proxy-v1 /tmp/musa-issue-6-transferred
python scripts/extract_embeddings.py \
  --checkpoint /home/giacolees/Projects/musa/data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output-dir /tmp/musa-issue-6-transferred --verify-cpu
python -m pytest tests -q
```

For the recorded CPU query, construct `ClapEncoder(checkpoint,device='cpu')`,
verify it with `verify_query_encoder`, create
`DenseIndex(Path('/tmp/musa-issue-6-transferred'),Path('/home/giacolees/Projects/musa'))`,
encode `['A bass loop.']` and call `index.search(vector,top_k=5)` twice.

## Observations

- Controlled interruption after 7 new rows: incomplete, 7 computed, zero failures.
- Resume: 393 new computations and 7 verified cache hits; complete `(400,512)`
  float32 matrix, zero failures. Final pass: zero computations, 400 cache hits.
- All bundle manifests reload with exact ordered canonical IDs/audio hashes and
  frozen config hash `5518d8402fca17d85ff9b22e15cbc0022b91cc6b03c0a6be76643236d0def74d`.
  Matrix SHA-256 `9b641222b007b0655fab0a801f084c36d3137709556939c0b548c4be4542cae7`.
- A separate process on the copied bundle passes actual CPU query compatibility:
  max coordinate difference `1.30385160446167e-07`, within `atol=rtol=1e-4`.
- Two CPU searches return identical five scores/IDs with existing contained paths;
  first result `fsld:169880`, score `0.4945625941763823`. Complete results in CPU query evidence.
- Tests cover distinct-vector ranking, ID ties, empty/subset candidates, missing
  paths, controlled and KeyboardInterrupt resume, failures/retry, source-byte changes,
  config/tokenizer mismatches, corrupt final matrices and normalized cache tampering.
  Final suite: 134 passed; existing short-input librosa warning only.
- No LaTeX edits; no thesis build required. Full numerical/cache bundles stay
  outside Git, committed evidence retains ordered identities, fingerprints and checks.

## Interpretation and limits

Acceptance establishes proxy coverage, numerical/artifact integrity, resume behavior
and portable exact retrieval. It does not establish annotation correctness, musical
or semantic relevance, full-library coverage, or benchmark latency. CPU/GPU text
agreement is tolerance based; identical rankings across hardware are not promised.
Extraction uses a single writer; concurrent writers to one directory are unsupported.
