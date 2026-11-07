# TASK-026: Compare standalone FIGMA retrieval with A/B/D

| Field | Value |
| --- | --- |
| ID | TASK-026 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-07 |
| Updated | 2026-11-07 |
| Dependencies | TASK-025 |
| GitHub issue | [#54](https://github.com/valeesGB/MUSA/issues/54) |

## Objective and confirmed scope

User clarified: use FIGMA as a standalone retrieval engine, not a reranker or
judge, and compare against existing A/B/D. Retrieve top five from the same full
library for the same ten development/pilot queries; assess with default simpler
MOSS relevance. Preserve final quarantine, previous evidence and retrieval defaults.
No paid calls, excluded-session access, new human data or merge. One agent.

## Historical pre-implementation handoff — 2026-11-07

Branch `task-026-figma-retrieval` starts at `d42de9191f01f50590bdfc6b1ec7458f29ce0adf`
(PR #53 head, unmerged). Issue #54 created. No FIGMA implementation, checkpoint
download, inference or result yet. No new tests run. Local source copies are in
ignored `output/figma-v1/source/`: official README, LICENSE, figma_model.py,
inference.py and requirements.txt at Git revision
`0180a03f72fa78ff821e41af6ba045be6b9b91d2`.

Isolated environment installation completed:
`/home/giacolees/.cache/musa-figma-venv`, Python 3.12.14, torch/torchaudio 2.9.1,
transformers 4.57.1, librosa 0.11.0, muq 0.1.0. Also numpy, soundfile, pyarrow,
pydantic, pytest and sentencepiece. This environment is not yet smoke-tested or
exported to a lockfile; record exact resolved packages before freezing.
No background commands remain. Both RTX A6000 GPUs were idle before setup.

## Verified source interface

Official inference is a dual encoder (MuQ audio + multilingual E5 text), with
learned Transformer projections and 512-dimensional normalized global embeddings.
Rank by cosine similarity. Upstream CLI preprocesses mono 24 kHz, first 10 seconds,
zero-padding shorter clips; text uses raw descriptions, max length 128, padding
max_length, truncation, E5 CLS pooling. No instruction prefix in official code.
Use these published defaults unless a documented compatibility fix is required;
do not tune on MOSS outcomes. Code MIT; composite checkpoint CC BY-NC 4.0 per README.

HF metadata inspected (files not downloaded):

| Repository | Revision | Main weight size |
| --- | --- | --- |
| nishitanand/FIGMA | ed03b15ada20dc77f7b75d338176bec8b0f42b0a | figma.ckpt: 3,838,497,572 bytes |
| OpenMuQ/MuQ-large-msd-iter | 0562a57814f6f8bbd9fdea0a25921a2fce1a841a | model.safetensors: 1,333,825,096 bytes |
| intfloat/multilingual-e5-large-instruct | 274baa43b0e13e37fafa6428dbc7938e62e5c439 | model.safetensors: 1,119,825,680 bytes |

Upstream `Figma.from_checkpoint` loads encoders by floating model IDs, then
`torch.load(weights_only=False)` and `load_state_dict(strict=False)`, checking only
missing projection keys. Review checkpoint contents and actual load coverage;
pin all encoder/tokenizer artifacts locally, hash-check source and weights, avoid
silently accepting unmatched encoder weights. Compatibility remains untested.

## Original implementation and verification plan

1. Freeze a separate FIGMA retrieval/comparison profile and resolved uv lock.
   Download pinned weights/tokenizer/configs and verify integrity. Smoke-test
   native audio/text embeddings and checkpoint key coverage before full extraction.
2. Reuse the verified full-library sample inventory from
   `data/processed/full_library_run/imported/dense/` (9,486 rows expected; verify),
   with original source hashes and canonical IDs. Implement resumable extraction,
   explicit failures, deterministic exact cosine search and canonical-ID tie breaks.
   Use the entire library, not just existing A/B/D candidates. Do not prefilter
   candidates based on judge limits or MOSS labels. FIGMA is text-only here;
   structured constraints remain a separate coverage/compliance consideration.
3. Freeze all ten non-final query IDs from simple-v2.1. Reuse A/B/D outputs unchanged.
   Retrieve FIGMA top five, retaining all 50 slots/exclusions. Preserve earliest-split
   audio ownership consistently across the enlarged pool; explicitly resolve new
   FIGMA development/pilot overlaps before judging. Do not infer final labels.
4. Build blinded MOSS requests for newly retrieved eligible query/audio units,
   preserving exact prompt/preprocessing/model identity. Reuse earlier labels only
   with validated matching input/runtime provenance; otherwise report fresh judgments
   distinctly. Keep FIGMA/system/rank/scores outside model input. Existing benchmark
   validation hardcodes A/B/D, so use a separate versioned extension without mutating
   old plans/artifacts or silently changing existing default behavior.
5. Freeze preference rule before inference: strong-match yield over fixed top-five
   slots, partial-match tie-break, exact ties retained. Report conditional assessed
   rates, rank-aware descriptive metrics if predeclared, per-query results, exclusions,
   latency/loading/extraction/token/cost separately. Compare FIGMA with A/B/D without
   claiming human accuracy or exact BPM/key compliance.
6. Test/resume/hash/tampering/final-isolation and independently recompute results.
   Record dated experiment, sanitized artifacts and source identities. Update task,
   registries, roadmap, context/status/decisions as appropriate. Commit, push and open
   PR against main with `Closes #54`; disclose unmerged PR #53 and its dependencies.
   Keep issue open until merge; do not merge. TASK-021 remains gated.

## Acceptance criteria

- [x] Pinned native FIGMA embeddings and full-library extraction verified.
- [x] Standalone top-five retrieval compared with A/B/D over identical non-final queries.
- [x] Blinded default MOSS assessment, full coverage and independent recount published.
- [x] Focused tests, resume and final isolation verified; PR ready, unmerged.

## Prior comparison and useful files

[TASK-025](TASK-025-moss-default-benchmark.md),
[experiment](../experiments/2026-11-07-moss-default-benchmark.md),
[report](../experiments/artifacts/default-moss-benchmark-v2.1/summary.md).
Previous result: A 20/50 strong labels, D 12/50, B 7/50; all 101 presentations valid,
10/10 cross-device consistency, 144 judging tests pass. Model-derived exploratory
semantic relevance only; prior MOSS diagnostic failures remain unchanged.

Implementation entry points: `src/musa/judging/benchmark.py`,
`scripts/benchmark_judges.py`, `src/musa/judging/simple.py`,
`src/musa/judging/pools.py`, `scripts/prepare_judge_pools.py`,
`src/musa/retrieval/dense.py`, `docs/design/retrieval-reproduction-v1.md`.
Original frozen pool: `output/judges/v1/pools/`; original benchmark private state:
`output/judges/default-v2.1/moss/`. Never read excluded human-session records.

## Initial execution progress — 2026-11-07

[Protocol](../evaluation/figma-retrieval-v1.md) frozen before outcomes.
Pinned model artifacts downloaded and verified; resolved `requirements/figma.lock`.
Native smoke passes with exact 968/968 checkpoint key coverage and normalized
(1,512) audio/text embeddings. Verified 9,486-row full-library inventory;
bounded two-row extraction and resume started. Seven new focused tests plus
six legacy benchmark tests pass. Full extraction is running on GPU 0.
[Experiment](../experiments/2026-11-07-figma-retrieval.md) owns commands and results.
Fresh labels will cover all eligible systems, with union ownership in the new
comparison and no changes to old evidence. Acceptance remains pending.

## Verified implementation — 2026-11-07

All 9,486 rows embedded; official loader and wrapper agree exactly on regular
and zero-frame source controls. All 50 FIGMA slots and 200 comparison slots are
preserved. Fresh MOSS: 133/133 valid, 10/10 cross-device consistency; strong yields
A 20/50, D 12/50, B 7/50, FIGMA 5/50. Independent recount reproduces summaries;
28 focused tests pass. Full-library cache-only replay computes zero vectors;
terminal judging resume preserves all manifests and byte-identical public evidence.
[Measured evidence](../experiments/2026-11-07-figma-retrieval.md) owns results and limits.
Implementation and delivery acceptance are met. [PR #55](https://github.com/valeesGB/MUSA/pull/55) is
ready for review against main, open/unmerged; issue #54 remains open until merge.
Implementation commit `bbfb35a`; unmerged #53/#51/#49/#47/#42–#46 prerequisites
are disclosed. Do not merge; TASK-021 remains gated.
