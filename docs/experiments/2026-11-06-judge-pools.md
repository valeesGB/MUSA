# Blinded top-five pool generation

## State

Recorded observations from TASK-017 on 2026-11-06. Pool generation supplies
reproducible evaluation inputs, not judge scores or perceived-relevance evidence.

## Updated

2026-11-06.

## Related records

[TASK-017](../tasks/TASK-017-judge-pools.md),
[RM-002](../roadmaps/RM-002-audio-language-judges.md),
[pool specification](../evaluation/judge-pools-v1.md),
[sanitized summary and verification](artifacts/judge-pools-v1/summary.json),
[experiment index](index.md).

## Question and reproducibility context

Can the unchanged full-library retrieval baseline produce deterministic, blinded
A/B/D top-five pools with complete rank accounting and audio-byte split isolation?

- Revision: parent `762af38` plus the pool module, CLI and tests committed with
  this record. Exact behavior-changing implementation hashes are in the runtime
  manifest and the sanitized receipt.
- Inputs: original 25-query listening suite and configuration file, verified
  full-library dense/acoustic bundles under `data/processed/full_library_run/imported/`,
  original full WAVs and adopted music CLAP checkpoint. No ranker setting changed.
- Protocol raw SHA-256:
  `c968505f1eb99cbe08b480e178e215dacf167f1a148e51cc9213b64a71622eaa`.
  Freeze receipt raw SHA-256:
  `58fa5e492cddbe0984fda8121114ae2cfbbd44abbac5e71e94d433c0bdb79115`.
- Environment: existing pinned retrieval environment, Python 3.12, PyTorch 2.5.1,
  Transformers 4.51.3, NumPy 1.26.4, librosa 0.11.0, soundfile 0.13.1;
  `CUDA_VISIBLE_DEVICES=1` selects workstation RTX A6000 GPU 1.
- Splits: original first query per category development, second pilot, last three
  final; protocol seed 20261106. No shuffle or outcome-dependent selection.
- An earlier preparation run loaded a provisional protocol and was set aside as
  `output/judges/v1/pools-superseded-protocol`; it is not acceptance evidence.
  Canonical runs use the final frozen protocol above. The CLI now rejects protocol
  mutation during generation.

## Commands

Working directory `/tmp/musa-pools`; protocol bundle supplied from the isolated
protocol worktree (identical frozen files to the committed bundle):

```sh
CUDA_VISIBLE_DEVICES=1 UV_PROJECT_ENVIRONMENT=/home/giacolees/Projects/musa/.venv \
  uv run --no-sync python scripts/prepare_judge_pools.py \
  --source-root /home/giacolees/Projects/musa \
  --protocol-dir /tmp/musa-protocol/benchmarks/judges/v1 \
  --output /home/giacolees/Projects/musa/output/judges/v1/pools --device cuda
```

Run the same command again with output `pools-repeat` in place of `pools`.
A stdlib verifier compares SHA-256 dictionaries for all relative files recursively,
checks ranks 1–5 for every query/system, hashes every public WAV, checks disjoint
ready audio hashes across splits, public field allowlists and no canonical-ID
leakage. Its sanitized outcomes are retained in the linked summary.

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/Projects/musa/.venv \
  uv run --no-sync pytest tests/test_judge_pools.py -q
git diff --check
```

## Outputs and observations

Large/runtime outputs remain outside Git in `output/judges/v1/pools` and
`pools-repeat`: `pool.json`, `private-map.json`, `summary.json`, `manifest.json`
and opaque original WAV copies. Git stores only aggregate counts, hashes and
verification outcomes; no raw human sessions were read or committed.

- All 25 English queries validate; five categories contain five queries each.
- Full bundle: 9,486 records, 9,479 distinct original audio hashes, seven byte
  duplicate groups (each adds one duplicate record). Perceptual duplicates were
  not measured.
- All 375 query/system/rank slots are retained: 257 ready memberships, 50 empty,
  48 longer than the frozen 30-second input limit and 20 withheld for cross-split
  byte overlap. No retrieval failure, missing source or corrupt source was observed.
- Deduplication produces 228 ready query/audio units: 49 development, 42 pilot,
  137 final. These are inputs, not rated coverage. Multiple system/rank memberships
  can point to the same unit.
- The old source trials contain top-one candidates only (A:25, B:23, D:23).
  Top-five lists here are regenerated; short/empty B/D outputs are preserved.
- Existing first-try human session excluded by explicit user instruction;
  zero usable sessions and zero matched human units. No participant file was opened.
- Targeted tests pass: three tests covering byte-twin deduplication, split
  quarantine, exact regeneration, public-field blinding, complete failure/empty
  ranks, missing/corrupt/hash-mismatched/long audio and invalid split partition.

## Interpretation and limits

The outputs establish reproducible preparation, integrity and blinding checks
within the inspected artifacts. They do not establish musical validity, model
quality, successful inference, human agreement or exhaustive retrieval recall.
Original broad role assignments (including acoustic guitar mapped to `keys` in
listen-02) are disclosed and preserved. Exact constraints remain separate from
perceptual relevance. Long loops are excluded rather than silently cropped;
byte-overlap quarantine and strict constraints reduce observed coverage and must
remain visible in later analysis denominators. Final retrieval/hash preparation
was allowed by the protocol; no final judge inference or final relevance output
was performed here.
