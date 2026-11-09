# Resumable Stable Audio 3 generation

## State

Implemented runner verified with offline checks and a five-request real diagnostic
smoke. Checkpoint access is authorized; musical accuracy remains unassessed.

## Updated

2026-11-09.

## Related records

[TASK-030](../tasks/TASK-030-audio-generation.md),
[contracts](generated-contracts-v1.md),
[verification](../experiments/2026-11-09-audio-generation.md).

## Runtime and access

Use the separate `.venv-generation` environment; never sync the CLAP environment
with these dependencies. `requirements/generation.lock` pins upstream source at
`790793b89ddceea612be9ce42ff6830d18f6fa57`, torch 2.7.1 CUDA 12.6 and dependencies.
The separate Flash Attention wheel lock pins FA2 2.8.3 for Python 3.12/torch 2.7.

```sh
uv venv --python 3.12 .venv-generation
uv pip sync --python .venv-generation/bin/python --extra-index-url https://download.pytorch.org/whl/cu126 --index-strategy unsafe-best-match requirements/generation.lock
uv pip install --python .venv-generation/bin/python --no-deps -r requirements/generation-flash.lock
uv pip install --python .venv-generation/bin/python --no-deps -e .
```

The two-step install avoids a Flash Attention source build that imports torch
before torch exists. Repeating sync removes Flash Attention; reinstall its lock
as the next step. The explicit index strategy searches PyPI and the official
PyTorch wheel index; otherwise the latter shadows newer upstream dependencies.

The selected repository is `stabilityai/stable-audio-3-medium`, checkpoint commit
`d4d3579395a8ac0df4ab13b5b1d7138ce7290f81`. Obtain access through the model's
Hugging Face page and configure local authentication outside the repository.
Download that exact snapshot with `huggingface_hub.snapshot_download` and retain
its bundled `t5gemma-b-b-ul2` encoder/tokenizer. No floating model download is used
by the adapter. Review both LICENSE.md and LICENSE_GEMMA.md before inference;
terms include the Stability AI Community License, incorporated acceptable-use
policy and Gemma terms. Research use is provided for in the Community License;
the bounded smoke retrieved/reviewed both license files after authorized gated
access. Later release rights must be assessed within TASK-034.

The upstream inference interface is documented at
https://github.com/Stability-AI/stable-audio-3/blob/790793b89ddceea612be9ce42ff6830d18f6fa57/docs/workflows/inference.md.
The adapter checks Python, source commit, torch/FA2 versions, one visible A6000,
an actual FA2 CUDA kernel, and required local snapshot files before starting an
attempt. It checks published Git blob/LFS identities from `requirements/generation-snapshot.json` and hashes all snapshot files, the complete installed package inventory,
GPU identity/driver, source implementation and configuration. Missing access or
runtime support is a blocker, never a model substitution.

## Execution and storage

```sh
uv run python scripts/generate_audio.py init data/generated/primary-v1 --collection-id sa3-medium-v1
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv-generation/bin/python scripts/generate_audio.py run data/generated/primary-v1 --snapshot /absolute/path/to/snapshots/d4d3579395a8ac0df4ab13b5b1d7138ce7290f81 --limit 1
uv run python scripts/generate_audio.py verify data/generated/primary-v1
```

Initialization copies frozen protocol bytes into the portable bundle and creates
all 48 scheduled requests/attempts. Exact English prompts use one fixed template:
role function, timbre, BPM, instrumental only and single isolated part. Prompts
remain request provenance. Eight steps, batch one, explicit plan seed and ten
seconds use upstream defaults for guidance, chunked decode and duration truncation.
The upstream API itself clamps and truncates its returned waveform; MUSA preserves
that returned tensor in floating-point WAV with no additional normalization,
cropping, resampling or channel conversion. Decoded PCM must round-trip exactly;
finite samples, dimensions, rate, duration and file hashes are recorded/verified.
Actual duration is observed rather than forced by an extra crop.

A nonblocking `flock` protects a single bundle writer. Audio and JSON records are
immutable content-addressed objects. fsync precedes publication; one fsynced atomic
manifest replacement is the transaction commit point. Old manifests never point to
partially replaced records. Unreferenced objects after a crash are retained as
forensic artifacts and never silently promoted to successes. Do not edit objects
or run garbage collection during a generation campaign.

Each attempt durably enters running before inference. Ordinary generator errors
become generation_failed; invalid output/WAV round-trip failures become decode_failed.
A process stop after the running commit becomes interrupted_uncertain on resume,
even if an orphan WAV exists. All terminal outcomes are skipped permanently.
Resume imports the complete manifest, verifies PCM and generator provenance, and
rejects changed configuration/environment/device before making generator calls.
`--limit 0` performs recovery without inference through the core runner; CLI
`verify` validates without mutating state. No replacement attempts are allocated.
Timings have timezone-aware running/terminal events; successful adapter calls also
save immutable runtime/peak CUDA allocation/reservation observations. CLI stdout
links the runtime observation object; retain stdout with experiment evidence.

Every usable original has seven explicit unresolved field labels, empty evidence,
no eligibility and unassessed semantic disposition. No classifier records or
validation receipts are invented. TASK-031 owns measurements/predictions.

## Separate diagnostic smoke (verified)

Initialize `data/generated/smoke-v1` and `data/generated/smoke-repeat-v1` with
collection IDs `sa3-smoke` and `sa3-smoke-repeat`. Execute only planned-001,
planned-013, planned-025 and planned-037 in the first bundle (`--limit 4
--attempt-ids planned-001 planned-013 planned-025 planned-037`), then planned-001
in the second (`--limit 1 --attempt-ids planned-001`). Both retain complete
48-row inventories; unsampled rows remain scheduled. These are diagnostic
bundles, never merged with the primary collection. Import/verify both, compare
repeated seed PCM and hashes, and record duration, runtime, GPU memory and observed
reproducibility. Do not infer musical accuracy from file integrity or equality.
The complete primary collection remains TASK-032.

The [recorded smoke](../experiments/2026-11-09-audio-generation.md) completed all
five requests and a zero-call replay. Reproduce the portable-bundle audit with
`uv run python scripts/report_generation_smoke.py --output /path/to/report.json`.
Decoded repeated-seed PCM matched exactly; WAV container timestamps differed.
