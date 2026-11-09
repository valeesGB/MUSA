# Stable Audio 3 generation runner verification

## State

Recorded software/runtime observations. TASK-030 remains blocked on checkpoint
access and bounded real smoke acceptance. No generated music or labels acquired.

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

## Access and license blocker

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

## Limits and next action

TODO: configure authorized Hugging Face access outside Git, retrieve the pinned
snapshot, review/accept applicable terms, then run the five-request diagnostic
procedure in the design note. Actual model duration, peak GPU memory, inference
runtime and repeated-seed reproducibility remain unmeasured. No musical accuracy,
independent label evidence, classifier validation or complete collection is
claimed. Smoke bundles must remain separate; TASK-032 owns full collection.
No LaTeX changes; no thesis build needed.

Delivery: [PR #77](https://github.com/valeesGB/MUSA/pull/77), draft/unmerged against
`roadmap/rm-003-generated-audio`. Issue #60 stays open; do not merge until real
smoke acceptance. Visible-device UUID availability was checked in the isolated
runtime and is bound in environment provenance to distinguish the two A6000s.
