# Prompt-derived labels and descriptive audio coherence

## State

Recorded observations for TASK-038. Independent accuracy remains unassessed.

## Updated

2026-11-09.

## Related records

[TASK-038](../tasks/TASK-038-prompt-coherence.md),
[design](../design/prompt-coherence-v1.md),
[report](artifacts/prompt-coherence-v1/coherence.md),
[JSON](artifacts/prompt-coherence-v1/coherence.json),
[timbre evidence](artifacts/prompt-coherence-v1/timbre-evidence.json),
[verification receipt](artifacts/prompt-coherence-v1/verification.json),
[checksums](artifacts/prompt-coherence-v1/checksums.json).

## Question and reproducibility context

Export all 48 frozen requests as dataset labels with separate descriptive audio
comparisons. Branch `issue-82-prompt-coherence` starts at integration commit
`cc514c5`. #82 was reopened from closed/not-planned under the user's explicit
reactivation. Source bundle `data/generated/primary-v1`, manifest SHA-256
`3a32e4e0d212a901f2bcabff8b8175cf93781f9238cd801942be924e8f977cff`.
No generation, acoustic extraction, training, independent annotation or source
label changes. Existing technical audit/validator supply integrity checks.

Policy and timbre descriptions were serialized before the first inference run.
`timbre-scoring-v1.json` SHA-256 is
`fc0353d6909d4852980b90dd1f18a2e25eaf877c8d56877740d0daa93a30554a`.
Pinned CLAP encoder, checkpoint, tokenizer, preprocessing and dependencies are
unchanged; CPU, seed 42, batch one, normalized vectors, float64 cosine products.
Complete concrete runtime metadata is in timbre-evidence.json. Repository `.venv`
uses Python 3.12.14; offline verification confirms no new model download needed.
Implementation and input hashes are in the sidecar and verification receipt.

## Commands

From repository root:

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python -m scripts.verify_prompt_coherence \
  --bundle data/generated/primary-v1 \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output docs/experiments/artifacts/prompt-coherence-v1
uv run python scripts/report_prompt_coherence.py \
  --bundle data/generated/primary-v1 \
  --timbre-evidence docs/experiments/artifacts/prompt-coherence-v1/timbre-evidence.json \
  --output docs/experiments/artifacts/prompt-coherence-v1
uv run pytest tests/test_prompt_coherence.py tests/test_generated_assessment.py tests/test_generated_collection_audit.py -q
uv run pytest -q
uv run python scripts/validate_generated_plan.py benchmarks/generated-v1/attempt-plan.json
git diff --check
```

## Outputs and observations

- All 48 attempts reconcile, with prompt labels and original audio hashes.
  All four requested characteristics have available evidence for all 48.
- All decoded duration deviations are zero seconds.
- Direct BPM absolute deviation: mean 25.220282639482637, minimum 0.74951171875,
  maximum 118.76802884615384 BPM. Signed/relative deviations and comparisons
  against half/double requested BPM remain separate in JSON.
- Requested-role competition ranks: first 33, second 10, third 3, fourth 2.
  Margin range -0.183620658421964 to 0.25111301490646293; mean
  0.05493340779601198. All four scores retained for every prediction;
  all 48 classifier outputs still abstain with null validation receipts.
- Bounded timbre scoring is feasible: 48 successful score pairs, no runtime
  failures. Requested timbre ranks first in 38 cases and second in 10.
  Margin range -0.05975332106389125 to 0.26821977029819344; mean
  0.09587671129537127. Complete scores and exact alternatives retained.
- Coverage and descriptive summaries by requested role, BPM and timbre are in JSON;
  Markdown shows group coverage and overall numerical summaries. No byte duplicates.
- Two report exports have identical bytes; every source file is unchanged.
  The receipt records all 1,213 source files unchanged, their snapshot digest and output hashes.
- Nine focused tests pass, including identity/hash errors, missing evidence,
  absent/failed attempts, BPM alternatives/deviations, ties, lower requested rank,
  conflicting histories, per-audio timbre failure, optional diagnostics and replay.
- Full suite: 310 passed, two existing Starlette/librosa warnings. An initial
  fixture used 2-dimensional mock embeddings; corrected to the required 512
  before final successful checks. Runtime emitted the upstream torch.meshgrid
  future-API warning; inference completed. No LaTeX edits/build required.

## Interpretation and limits

Ranks and cosine margins describe relative prompt consistency only. Tempo intent
is not reference ground truth. Two timbres within the requested role are a bounded
contrast, not an open-vocabulary instrument recognizer. Shared CLAP representation
is not independent validation. Numerical results may vary with a changed runtime;
replay of saved scoring evidence is deterministic. No categorical musical-quality
pass, calibrated probabilities or minimum collection acceptance rate is defined.

Original audio, protocol/freeze, histories and null receipts remain unchanged.
Key stays not_requested; no optional acoustic computation or annotation acquisition
is required. TASK-034 owns the release and access/license/reproduction packaging.

Delivery: [PR #83](https://github.com/valeesGB/MUSA/pull/83) targets `roadmap/rm-003-generated-audio`,
open/unmerged. #82 remains open until merge.
