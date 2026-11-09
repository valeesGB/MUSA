# Stable Audio 3 generation runner verification

## State

Recorded TASK-030 software/runtime and bounded real-smoke acceptance. Checkpoint
access is now authorized. Five diagnostic outputs generated; no semantic labels
or classifier validation acquired. Earlier access-blocker observations below are historical.

## Updated

2026-11-09.

## Related records

[TASK-030](../tasks/TASK-030-audio-generation.md),
[design/reproduction](../design/audio-generation-v1.md),
[contracts](../design/generated-contracts-v1.md).

## Context and inputs

Branch `issue-60-audio-generation`, based on updated roadmap branch `1021af7`.
PR #75 is confirmed merged at 2026-11-09T15:49:50Z; its bundle API is reused.
PR #76's additional inventory API is retained unchanged. Inputs are the frozen
48-attempt plan and protocol, unchanged FSLD artifacts, and offline fake PCM tests.
The separate Python 3.12.14 `.venv-generation` uses the committed generation locks;
existing retrieval/CLAP dependency files and environment are preserved.

## Commands and observations

```sh
uv run pytest tests/test_generation_runner.py -q
uv run pytest -q
uv run python scripts/validate_generated_plan.py
uv run python scripts/generate_audio.py init data/generated/primary-v1 --collection-id sa3-medium-v1
uv run python scripts/generate_audio.py verify data/generated/primary-v1
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv-generation/bin/python scripts/generate_audio.py verify data/generated/primary-v1
git diff --check
git diff --name-only origin/roadmap/rm-003-generated-audio -- benchmarks src/musa/retrieval src/musa/screening tests/fixtures data
```

- 12 focused tests and 278 full-suite tests pass (two existing Starlette/librosa warnings).
- Offline tests cover a completed 48-attempt fake-PCM run, zero generator calls
  on completed restart, all seven unresolved labels per original, copied-root
  portability, generation/decode failure accounting, configuration drift, corrupt
  audio, single-writer contention, bounded diagnostic subsets, unknown IDs, failed
  WAV round trip, and interruptions before inference, after inference, after WAV
  publication and after terminal commit. An injected manifest-write failure leaves
  the previous complete snapshot readable and recovers as interrupted_uncertain.
- The local primary bundle has 48 scheduled attempts, 96 records, zero inference
  calls and no audio. Its path is ignored by Git. Initialization/verification pass
  in both repository and isolated generation environments.
- Frozen-plan validator retains 48 attempts, 24 families, 12 attempts per role,
  480 requested seconds. Plan SHA-256 remains
  `9bdf11f03a6161dd811e172d73098f3cbe537d970370235606b7e439b72cf81d`;
  protocol remains `65eae1563ca032e9ab051d6a581f69c53819c7a48c17a8a362d1c3dc8e1442ed`.
- GPU runtime check: NVIDIA RTX A6000, compute capability 8.6, driver 615.78.08;
  one GPU visible with CUDA_VISIBLE_DEVICES=0. Installed torch 2.7.1+cu126 reports
  CUDA 12.6 and CXX11 ABI true. FA2 2.8.3 official Python 3.12/torch 2.7/ABI true
  wheel installs, imports, and executes a finite fp16 attention kernel on CUDA
  (`q` shape 1×32×2×64; synchronized). `StableAudioModel` imports successfully.
  This verifies a CUDA kernel and imports, not full model compatibility/memory.
- Upstream source pinned to `790793b89ddceea612be9ce42ff6830d18f6fa57`; checkpoint
  API reports commit `d4d3579395a8ac0df4ab13b5b1d7138ce7290f81`, gated auto.
  Published file sizes/Git blob identities/LFS hashes are preserved in
  `requirements/generation-snapshot.json` and checked before execution. Published
  model-weight SHA-256 is `48d9c65e290e7bcd5194e0633bfc2424a59ee9683f5c2d58762d997b7d8ce0b5`;
  local weight verification is pending download, not implied by metadata access.
- Whitespace check passes. Preservation diff over frozen benchmarks, retrieval/
  screening source, existing fixtures and tracked data is empty.

## Initial access and license blocker (resolved)

`huggingface_hub.get_token()` reports no cached authentication. HTTP GET against
pinned-revision LICENSE.md returns 200; LICENSE_GEMMA.md, model_config.json and
model.safetensors return 401. No credentials are saved in the repository. The
public Community License provides for research/non-commercial use, includes use
restrictions and attribution/distribution provisions; the model card separately
requires Gemma terms acceptance. Gated Gemma terms have not been retrieved here.
Access/license acceptance is incomplete; no inference was attempted and no
alternative model was used.

Sources inspected: [pinned upstream inference interface](https://github.com/Stability-AI/stable-audio-3/blob/790793b89ddceea612be9ce42ff6830d18f6fa57/docs/workflows/inference.md),
[pinned Community License](https://huggingface.co/stabilityai/stable-audio-3-medium/blob/d4d3579395a8ac0df4ab13b5b1d7138ce7290f81/LICENSE.md),
[model card/access](https://huggingface.co/stabilityai/stable-audio-3-medium),
[FA2 release](https://github.com/Dao-AILab/flash-attention/releases/tag/v2.8.3).

## Authorized access and bounded real smoke

The user configured HF_TOKEN in the ignored `.env` and completed gated access.
The first authenticated check returned 403 GatedRepo; after the user's second
retry, pinned LICENSE_GEMMA.md, model_config.json and model.safetensors returned
200. No token value was printed, logged or committed. Both license files were
retrieved/reviewed before inference. Gemma terms include use restrictions and
redistribution conditions; this local instrumental research smoke does not publish
weights or establish rights for a later dataset release.

Downloaded all 17 snapshot files to the ignored
`data/models/stable-audio-3/hub/` cache with the committed revision. Every
published Git blob/LFS identity and size passed the adapter's preflight.
Generation implementation revision: `8e96236` (unchanged during smoke).
All inference used the pinned isolated runtime, CUDA_VISIBLE_DEVICES=0,
HF_HUB_OFFLINE=1 and TRANSFORMERS_OFFLINE=1. No inference network downloads,
substitute model, extra primary attempt or classifier-based filtering occurred.

Reproduction (repository root; token already configured outside Git):

```sh
uv run --env-file .env --no-project --python .venv-generation/bin/python python - <<'PYCODE'
from huggingface_hub import snapshot_download
snapshot_download('stabilityai/stable-audio-3-medium',
    revision='d4d3579395a8ac0df4ab13b5b1d7138ce7290f81',
    cache_dir='data/models/stable-audio-3/hub')
PYCODE
uv run python scripts/generate_audio.py init data/generated/smoke-v1 --collection-id sa3-smoke
uv run python scripts/generate_audio.py init data/generated/smoke-repeat-v1 --collection-id sa3-smoke-repeat
```

Use the snapshot path returned by download for each run. Commands below abbreviate
it as SNAPSHOT; the actual run used the above cache's pinned snapshot directory.
Each generation command had the offline/GPU environment controls stated above.

```sh
.venv-generation/bin/python -u scripts/generate_audio.py run data/generated/smoke-v1 --snapshot "$SNAPSHOT" --limit 1 --attempt-ids planned-001 > data/generated/smoke-v1/run-001.log 2>&1
.venv-generation/bin/python -u scripts/generate_audio.py run data/generated/smoke-v1 --snapshot "$SNAPSHOT" --limit 3 --attempt-ids planned-013 planned-025 planned-037 > data/generated/smoke-v1/run-roles.log 2>&1
.venv-generation/bin/python -u scripts/generate_audio.py run data/generated/smoke-repeat-v1 --snapshot "$SNAPSHOT" --limit 1 --attempt-ids planned-001 > data/generated/smoke-repeat-v1/run-repeat.log 2>&1
.venv-generation/bin/python -u scripts/generate_audio.py run data/generated/smoke-v1 --snapshot "$SNAPSHOT" --limit 4 --attempt-ids planned-001 planned-013 planned-025 planned-037 > data/generated/smoke-v1/run-replay.log 2>&1
uv run python scripts/report_generation_smoke.py --output docs/experiments/artifacts/generated-smoke-v1/report.json
uv run python scripts/generate_audio.py verify data/generated/smoke-v1
uv run python scripts/generate_audio.py verify data/generated/smoke-repeat-v1
uv run python scripts/generate_audio.py verify data/generated/primary-v1
```

[Machine-readable report](artifacts/generated-smoke-v1/report.json) binds the
bundle manifests, exact prompts/seeds, audio/checkpoint/configuration/environment
hashes, runtime observations and repeated-seed comparison. Large WAVs and model
weights stay outside Git; CLI logs and complete bundles remain under ignored data.
The report script verifies manifest/PCM, checks diagnostic inventories and resolves
checksummed runtime objects from CLI logs. It can regenerate the report locally.

| Requested role (intent only) | Attempt | Duration | Generation/decode seconds | Peak allocated bytes | Peak reserved bytes |
| --- | --- | --- | --- | --- | --- |
| bass | planned-001 | 10 s | 1.537 | 5430407680 | 9841934336 |
| drums | planned-013 | 10 s | 1.268 | 5431980544 | 9841934336 |
| keys | planned-025 | 10 s | 0.678 | 5431980544 | 9841934336 |
| lead | planned-037 | 10 s | 0.664 | 5431980544 | 9841934336 |
| bass repeated, separate process | planned-001 | 10 s | 1.254 | 5430407680 | 9841934336 |

Every output is FLOAT WAV, 441000 frames × two channels at 44100 Hz, with finite
PCM and exact WAV encode/decode round-trip validation. Runtime excludes snapshot
verification/model loading and includes generation, decoding and CPU transfer.
CUDA allocation/reservation are torch allocator peaks after model loading, not
whole-system memory or a complete startup peak. Loading emitted the upstream
weight_norm deprecation warning; no missing-key error or generation failure.

The repeated prompt/seed in a fresh process has exactly identical decoded PCM:
maximum absolute sample difference 0; decoded PCM SHA-256
`ca6f467a43cdcd96c7503b7a374f59279c417b08ae0bba7666209c93f0163450`.
WAV SHA-256 differs: the only differing container byte is offset 60, inside the
libsndfile PEAK timestamp (1794243924 versus 1794244061). No audio/header rewriting
was applied to force file-hash equality. This is one observed repeated request on
this pinned hardware/runtime, not a cross-platform determinism guarantee.

Replaying all four completed diagnostic IDs produced **zero generator calls**.
Original smoke: four usable, 44 scheduled, 136 records, 28 unresolved field labels.
Repeat smoke: one usable, 47 scheduled, 106 records, seven unresolved labels.
No running/failed/uncertain outcomes, predictions, annotations or reviews remain.
Both bundles were copied into temporary roots and passed load_bundle plus PCM
verification; labels are null/unresolved/ineligible and disposition unassessed.
Primary bundle remains 48 scheduled, 96 records, zero generated audio. Frozen-plan
hashes and tracked FSLD/retrieval/screening artifacts remain unchanged.

## Limits and next action

TASK-030 acceptance is met by software checks plus bounded real smoke. Actual
musical role/timbre/tempo adherence and musical accuracy are unassessed; prompt
intent and file integrity are not semantic validation. TASK-031 owns descriptor/
prediction processing; TASK-032 owns the complete primary collection. Independent
labels/validation remain TASK-035/037. No LaTeX changes or thesis build.

Delivery: [PR #77](https://github.com/valeesGB/MUSA/pull/77), unmerged against
`roadmap/rm-003-generated-audio`, ready for review after this evidence update.
Issue #60 remains open until merge; merging is left to the user.
