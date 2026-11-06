# Generation-time judgment format remediation

## State

Recorded real development smoke and software verification. Local/caption format
acceptance is met for amended configurations; hosted real smoke remains blocked.
No pilot reliability, final retrieval result or human agreement is claimed.

## Updated

2026-11-06.

## Related records

[TASK-019](../tasks/TASK-019-judge-adapters.md), [draft PR #46](https://github.com/valeesGB/MUSA/pull/46),
[v1.1 amendment](../evaluation/judge-protocol-v1.1.md),
[complete raw judgments/configurations and inventories](artifacts/judge-structured-smoke-v1.1/results.json),
[initial local failures](2026-11-06-local-judge-smoke.md),
[initial caption failures](2026-11-06-caption-adapter-smoke.md), [experiment index](index.md).

## Reproducibility context

Branch `issue-36-judge-execution`, integrated sources committed with this record.
The linked artifact records exact implementation/package-lock/protocol/prompt
hashes, requested model revisions, source/processed audio hashes, independent
caption provenance, raw responses, parsed judgments, usage and manifest hashes.
Models remain the surveyed pinned Qwen2-Audio and Qwen2.5-7B-Instruct snapshots.
Runtime: existing isolated Python 3.12.14 judge environment, PyTorch 2.5.1,
Transformers 4.51.3, new `lm-format-enforcer==0.11.3`/`interegular==0.3.3` in
`requirements/judges.lock`. Local audio uses RTX A6000 CUDA0; text uses CUDA1.

The v1.1 amendment was frozen before these checks. Natural-language prompts,
rubrics, splits, controls and analysis are unchanged; generation-time grammar is
explicitly versioned and cache-bound. No completed output was repaired. Retained
v1 failures have not been relabeled or removed. No pilot/final outcome was read.

## Commands

Run from the repository root; the measured environment is external to the checkout:

```sh
export UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv
uv run --no-sync python scripts/smoke_local_judge.py \
  --pool output/judges/v1/pools/pool.json \
  --protocol-dir benchmarks/judges/v1.1 \
  --output output/judges/v1.1/local-development-smoke --device cuda:0
uv run --no-sync python scripts/smoke_caption_judge.py \
  --input-manifest output/judges/v1/smoke-caption/text-judge/INPUT_KEY.json \
  --protocol-dir benchmarks/judges/v1.1 \
  --output output/judges/v1.1/caption-development-smoke --device cuda:1
```

Replace `INPUT_KEY.json` with the sole preserved original text-judge manifest in
that directory. Its exact hash is in `caption-development-smoke-receipt.json`.
The replay validates that query/audio match a development pool unit. It retains
the original independently generated caption and provenance, including its earlier
processed-waveform snapshot; it does not regenerate or relabel that caption.
The pairwise caption case duplicates that input under a second opaque ID.

```sh
uv run --no-sync pytest -q tests/test_judge_structured.py \
  tests/test_judge_configuration.py tests/test_judge_runner.py \
  tests/test_judge_local.py tests/test_judge_hosted.py \
  tests/test_judge_caption.py tests/test_judge_protocol.py
git diff --check
```

## Observations

All four final integrated smoke requests completed with one provider attempt each,
strict schema validation and exact request/candidate binding. No timeout occurred.

| Family / mode | Result | Semantic scores | Preference | Generation seconds |
| --- | --- | --- | --- | --- |
| Local / pointwise | Valid rating | 3 | not applicable | 9.145 |
| Local / pairwise | Valid ratings | 3, 3 | first | 15.607 |
| Caption / pointwise | Valid abstention | null | not applicable | 11.018 |
| Caption / identical pair | Valid ratings | 1, 1 | tie | 20.499 |

The identical caption's pointwise abstention versus pairwise ratings demonstrates
that schema compliance does not establish consistent judgment. The local pair's
equal ordinal scores and first preference are preserved, not rounded or corrected.

Final local format initialization took 4.196/4.946 seconds; peak allocated VRAM
was 17,675,603,968/17,848,776,192 bytes. Text pairwise initialization took 1.704
seconds and peak allocated VRAM was 15,530,486,272 bytes. Full timings, first-load
accounting and token counts are in the saved records; no cost/throughput estimate
is inferred from these few cases. Local API charge is zero; hardware/power costs
are unmeasured. No hosted inference or paid call was made.

Fifty-eight targeted tests pass, including actual character-parser acceptance,
metadata/range/capability/evidence rejection, preserved v1 freeze contents,
cache/runtime identity and tokenizer special-ID traversal. The special-ID test
verifies one metadata conversion for the vocabulary pass, avoiding the audio
model's repeated special-token conversion bottleneck.

Two initial audio setup attempts were interrupted before producing judgments:
an unnecessarily large grammar and repeated special-ID conversion were diagnosed
and fixed. Their interrupted reservations remain under the two
`local-development-smoke-interrupted-*` directories. A preliminary caption run
also remains under `caption-development-smoke-before-tokenizer-optimization`.
The artifact inventories all four earlier records separately; they are not silently
counted as final smoke successes or used as pilot reliability samples.

## Limits and next action

These are format/functionality checks on development data, with no independent
musical correctness or reliability established. The earlier hallucinated silence
caption remains a measured limitation. TASK-020 needs a fresh amended-protocol
pilot; no final gate has been passed. TASK-019 remains blocked solely on verified
free-only hosted access and a real hosted schema-valid smoke. Keep PR #46 draft
and issue #36 open until that acceptance gap is resolved.
