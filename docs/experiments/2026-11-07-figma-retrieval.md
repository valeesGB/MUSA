# Standalone FIGMA full-library retrieval versus A/B/D

## State

Completed exploratory retrieval and fresh MOSS comparison; independently verified.

## Updated

2026-11-07.

## Related records

[TASK-026](../tasks/TASK-026-figma-retrieval.md),
[frozen protocol](../evaluation/figma-retrieval-v1.md),
[original A/B/D benchmark](2026-11-07-moss-default-benchmark.md).

## Question and reproducibility context

Compare standalone FIGMA text retrieval against unchanged A/B/D ranked results
for ten development/pilot queries using simpler MOSS. Branch starts at
`d42de9191f01f50590bdfc6b1ec7458f29ce0adf` (unmerged PR #53); new implementation
and protocol are working-tree changes during the run. No model-derived outcome
selects settings or changes retrieval defaults.

The authoritative dense bundle verifies 9,486 full-library sample records.
FIGMA receives mono 24 kHz, first ten seconds with zero padding, raw descriptions,
max-length 128 tokenizer padding/truncation, and official normalized global
embeddings. Exact float64 cosine scores break ties by canonical sample ID.
All library members are searched before judging eligibility. Full source/model
revision identities are in the protocol; resolved packages in
`requirements/figma.lock`. The upstream code is MIT; composite checkpoint is
CC BY-NC 4.0 according to the pinned official README.

Preparation downloads pinned source with fixed SHA-256 checks and Hub artifacts
with revision and Git-blob/LFS hash checks. Encoders load from local paths.
`weights_only=True` and strict state loading replace upstream permissive loading;
no architecture, projection, preprocessing or scoring change is introduced.
Native smoke observed exactly 968 expected and 968 supplied keys, no missing,
unexpected or shape-mismatched weights. Audio and text each return valid unit
vectors of shape (1, 512). Initial measured model load was 17.162 seconds.
The official [B, 1, samples] audio interface works without a compatibility patch.

## Commands

From repository root, use the isolated FIGMA environment:

```sh
export UV_PROJECT_ENVIRONMENT="$HOME/.cache/musa-figma-venv"
uv pip sync --python "$UV_PROJECT_ENVIRONMENT/bin/python" requirements/figma.lock
uv run --no-sync python scripts/prepare_figma.py
uv run --no-sync python scripts/figma_retrieval.py smoke
OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 uv run --no-sync python scripts/figma_retrieval.py extract --max-new 2
OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 uv run --no-sync python scripts/figma_retrieval.py extract
OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 uv run --no-sync python scripts/figma_retrieval.py retrieve
```

The bounded extraction completed two new rows, then returned incomplete as
intended. The subsequent extraction resumes the same directory and validates
source bytes and cache receipts. One writer per output directory is required.

Use the existing isolated MOSS environment for comparison:

```sh
export UV_PROJECT_ENVIRONMENT="$HOME/.cache/musa-moss-venv"
uv run --no-sync python scripts/compare_figma.py prepare
uv run --no-sync python scripts/compare_figma.py run
uv run --no-sync python scripts/compare_figma.py summarize
uv run --no-sync python scripts/compare_figma.py verify
uv run --no-sync python scripts/verify_figma_comparison.py docs/experiments/artifacts/figma-retrieval-v1/comparison.json
```

## Outputs and observations

Private model files, numerical caches and full-library state: `output/figma-v1/`.
Fresh comparison journals: `output/judges/figma-v1/moss/`.
Sanitized [comparison](artifacts/figma-retrieval-v1/comparison.json),
[report](artifacts/figma-retrieval-v1/summary.md),
[retrieval ranks](artifacts/figma-retrieval-v1/retrieval.json),
[independent verification](artifacts/figma-retrieval-v1/verification.json), and
[resume checks](artifacts/figma-retrieval-v1/resume-verification.json) preserve
results and provenance. Model weights and numerical library matrices remain ignored.

Thirteen focused FIGMA and legacy benchmark tests pass at this stage. No
LaTeX changed. Original benchmark artifacts and final query labels remain untouched.

## Interpretation and limits

Union ownership is recomputed development-before-pilot across all non-final
A/B/D/FIGMA slots, including over-limit clips. New development overlaps can
withhold previously eligible pilot slots in this new comparison. Original
benchmarks remain historical evidence. All eligible units receive fresh MOSS
labels; none is assumed reusable after implementation/runtime extension.

Preference is strong-match yield over fixed 50 slots, then partial-match yield;
exact ties remain. Conditional assessed rates expose unequal eligibility. These
model labels do not establish human relevance accuracy, exact BPM/key compliance,
validated reliability or a final go. Earlier MOSS failures remain unchanged.
TASK-021 remains gated; final quarantine must include new non-final audio before
any future study admission. No paid calls, excluded human-session access, new
human data or merge.

## First-pass empty-source observation

First full pass: 9,485 vectors, one wrapper rejection for the zero-frame WAV
`fsld:395035` (byte hash
`1dd716e221cc440f397563c731c733ebd7c12364cab0f54ac9038d4b33c5a1ac`).
The verified source decodes to shape (0,1) at 44.1 kHz. Preserve the first-pass
manifest. Upstream pads even empty waveforms; remove the extra wrapper rejection
and resume the uncached row before retrieval. This follows official source,
not MOSS outcomes. Cached nonempty vectors retain identical preprocessing.
First-pass wall time: 310.502 seconds, 9 cache hits (seven duplicate-byte hits
plus the bounded first two rows), 9,477 attempted new row computations.

## Completed retrieval and frozen comparison inputs

Resume completed all 9,486 rows: one new computation, 9,485 validated cache hits,
zero remaining failures, 25.925 seconds for source/cache validation and extraction.
The full matrix SHA-256 is
`8d2f2897c80a317b45ee8b0f8d8a21cad33770265167a561ec91a06d29c4cc80`.
Wrapper and upstream loader embeddings agree exactly (maximum absolute difference
0.0) for a regular source and the zero-frame source. The final smoke preserves
both checks.

Standalone retrieval produced all 50 FIGMA slots. Ten text encodings total
0.236329 seconds; exact ranking totals 0.184001 seconds, measured separately
from model loading. These are one sequential warm-model pass, not a cold-latency
benchmark or a hardware-normalized comparison with A/B/D.

| System | Ready slots | Empty | Input limit | Split overlap |
| --- | --- | --- | --- | --- |
| A | 36 | 0 | 13 | 1 |
| B | 33 | 11 | 5 | 1 |
| D | 28 | 11 | 9 | 2 |
| FIGMA | 33 | 0 | 16 | 1 |

Union ownership newly withholds D/listen-07/rank-3; the old status was input-limit,
so no old eligible slot loses assessment. Save a new non-final ownership ledger
for future quarantine review, while preserving original pool bytes and results.
There are 123 unique ordinary query/audio units and ten cross-device controls.
Bounded judging completed four valid fresh presentations; full judging resumes
them with no retry-budget reset or label reuse from the original benchmark.

## Completed MOSS comparison and verification

| System | Strong / fixed 50 | Assessed slots | Strong / assessed |
| --- | --- | --- | --- |
| A | 20/50 | 36 | 55.56% |
| D | 12/50 | 28 | 42.86% |
| B | 7/50 | 33 | 21.21% |
| FIGMA | 5/50 | 33 | 15.15% |

All 133 fresh presentations (123 ordinary, ten controls) completed with valid
responses; zero failed/missing work. All labels are strong-match or no-match;
no partial-match or insufficient-evidence label occurred. Cross-device labels
agree 10/10. The frozen preference is A, with five unique query wins and five
shared wins. FIGMA has no unique wins and shares three all-no-match query ties.
The independent raw-response recount reproduces all 200 slots, per-query and
overall preference, conditional rates, resources and cross-device agreement.
Fresh A/B/D labels yield the same aggregate counts as the historical benchmark;
none was reused.

MOSS preflight wall time is 34.593 seconds; remaining work takes 636.026 seconds
with two independent GPU replicas. Aggregate generation work is 1,225.040 seconds,
model loads 22.438 seconds, and format setup 34.481 seconds, including both phases.
Input/output token totals: 47,580 / 4,728. Peak allocated VRAM is 18,411,665,408
bytes on device 0 and 18,410,588,160 bytes on device 1. API charge zero; hardware
and electricity cost are unmeasured. FIGMA retrieval-model loading is separately
16.352 seconds; FIGMA peak VRAM was not instrumented. Warm text/ranking timings
above do not include loading or the offline extraction passes.

Full-library cache-only replay validates all source hashes and 9,486 cache hits,
computes zero vectors, and preserves the matrix hash (25.333 seconds). Terminal
MOSS resume takes 0.796 seconds, leaves all 133 manifest hashes unchanged and
regenerates byte-identical sanitized comparison evidence. The four bounded-phase
manifest hashes and nine pre-existing evidence/pool files are unchanged.

Final focused command (28 passed):

```sh
uv run --no-sync pytest -q tests/test_figma_retrieval.py tests/test_figma_comparison.py tests/test_judge_simple.py tests/test_judge_benchmark.py
uv run --no-sync python scripts/report_figma.py
```

Tests cover canonical ranking ties, malformed vectors, source/cache tampering,
interruption/resume, explicit failure retry, stale identity, full slot coverage,
blinded deduplication, final isolation, union ownership and resealed summary
corruption. No manuscript edits or LaTeX build. The GitHub connector returns 404;
authenticated CLI readback confirms main as default, issue #54 open, and PR #53
open/unmerged at the starting commit.

Delivery: [PR #55](https://github.com/valeesGB/MUSA/pull/55), ready for review against main,
open/unmerged; issue #54 remains open until merge. Based on unmerged PR #53
and its #51/#49/#47/#42–#46 prerequisite chain. No merge performed.
