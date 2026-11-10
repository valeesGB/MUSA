# Expanded generated-audio release

## State

Recorded TASK-034 generation, analysis and descriptive coherence observations.
Package verification is recorded in the linked receipt.

## Updated

2026-11-09.

## Related records

[TASK-034](../tasks/TASK-034-synthetic-report.md),
[release design](../design/generated-release-v1.md),
[original collection](2026-11-09-generated-collection.md),
[coherence evidence](2026-11-09-prompt-coherence.md).

## Question and reproducibility context

Branch `issue-64-expanded-release` starts from the roadmap integration branch.
Implementation/evidence commit: `3558a5f`; [PR #84](https://github.com/valeesGB/MUSA/pull/84)
is open/unmerged against `roadmap/rm-003-generated-audio`. Issue #64 remains open.
The accepted plan preserves all original audio/records and expands to 192 attempts.
48 original A/42–43 outputs are reused; 144 new A/44–45 and B/42–45 slots are
initialized in `data/generated/expansion-v1`, collection `sa3-expansion-v1`.
The two timbres within each of four roles, tempos 80/110/140 and ten-second controls
remain fixed. Exact prompt requests were committed to immutable bundle objects
before the first inference. The expansion plan, prompt catalog and freeze receipt
live in `benchmarks/generated-expansion-v1/`. No outcome-selected prompts or tuning.

Generation uses the existing isolated Python 3.12 environment and pinned Stable
Audio 3 Medium checkpoint/source, torch 2.7.1 CUDA 12.6, FA2 2.8.3, eight steps,
batch one, one exposed RTX A6000. Analysis/scoring use the existing `.venv` and
pinned CPU CLAP. See linked designs and `requirements/generation*.lock` and
`requirements/clap.lock`; no environment dependency changes or model downloads.

## Commands

From repository root, with existing environments/snapshots:

```sh
uv run python scripts/generate_audio.py init data/generated/expansion-v1 --collection-id sa3-expansion-v1 --expansion
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run --no-project --python .venv-generation/bin/python python -u scripts/generate_audio.py run data/generated/expansion-v1 --snapshot data/models/stable-audio-3/hub/models--stabilityai--stable-audio-3-medium/snapshots/d4d3579395a8ac0df4ab13b5b1d7138ce7290f81 --limit 144 > data/generated/expansion-v1/generation.log 2>&1
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python scripts/analyze_generated.py process data/generated/expansion-v1 --cache data/generated/expansion-analysis-cache-v1 --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt --device cpu > data/generated/expansion-v1/analysis.log 2>&1
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python -m scripts.verify_prompt_coherence --bundle data/generated/expansion-v1 --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt --output docs/experiments/artifacts/expanded-release-v1/coherence
uv run python -m scripts.record_expansion_execution --bundle data/generated/expansion-v1 --original-execution docs/experiments/artifacts/generated-collection-v1/execution.json --output docs/experiments/artifacts/expanded-release-v1/execution.json
uv run python -m scripts.release_generated build --original data/generated/primary-v1 --expansion data/generated/expansion-v1 --original-timbre docs/experiments/artifacts/prompt-coherence-v1/timbre-evidence.json --expansion-timbre docs/experiments/artifacts/expanded-release-v1/coherence/timbre-evidence.json --destination data/releases/generated-192-v1 --execution-evidence docs/experiments/artifacts/expanded-release-v1/execution.json --receipt docs/experiments/artifacts/expanded-release-v1/verification.json
uv run python -m scripts.release_generated verify data/releases/generated-192-v1
uv run pytest -q
git diff --check
```

The first generation invocation accidentally selected the project `.venv` despite
`--python`; its preflight failed with missing Flash Attention before any attempt
started. Adding `--no-project` selects the correct existing generation runtime.
No generation attempt was consumed by this preflight failure.

The scoring wrapper initially redirected its log inside the audited source bundle,
which changes the log bytes during the immutability check. Scoring artifacts were
preserved; verification was repeated from saved timbre evidence with logging
outside the bundle. This repeats no inference. Use `--timbre-evidence` on
`verify_prompt_coherence` for this inference-free byte replay.

## Outputs and observations

- All 144 new attempts are usable; no generation/decode failures, interruptions,
  scheduled or running outcomes. Generation replay makes zero calls. Combined yield
  is 192/192 usable, exactly 48 preserved and 144 new. Each role has 48 requests,
  each tempo 64, each timbre 24, each template 96 and each seed 48.
- All 192 outputs have available duration/BPM/role/timbre comparisons. Every
  duration is exactly ten seconds (1,920 seconds of audio total). Mean absolute
  direct BPM deviation is 25.417984910769718 BPM; half/double comparisons remain
  separate. Requested-role competition ranks: 126 first, 42 second, 15 third,
  nine fourth. Requested-timbre ranks: 161 first, 31 second.
- All 96 matched template pairs are available. B-minus-A mean direct BPM absolute
  deviation is +2.411465301957244 BPM; duration deviation difference is zero;
  role margin difference is -0.01858428796494659 and timbre margin difference
  +0.0106015240085787. These are descriptive differences within the fixed matrix,
  not tests of general superiority. Exact ties, scores, ranks and all 48 four-seed
  groups/spreads are retained in the package report and compact comparison summary.
- New generation receipts total 97.3048893448431 seconds inside generation calls
  (excluding model initialization/preflight), and 427.711898 seconds between first
  running and final terminal event. New WAV storage is 508,044,672 bytes.
  [Execution receipts](artifacts/expanded-release-v1/execution.json) include original
  timings separately; original generation was not repeated.
- Analysis processes all 144 originals with zero descriptor-field or role failures.
  Every role prediction abstains; all validation receipts remain null. Source bundle
  records preserve measurements and unresolved label histories separately.
- Scoring/export replay is byte-identical from saved evidence and source-preserving:
  [coherence verification](artifacts/expanded-release-v1/coherence/verification.json).
  The original full-file snapshot still matches the previous TASK-038 digest:
  [preservation receipt](artifacts/expanded-release-v1/preservation.json).
- [Local package verification](artifacts/expanded-release-v1/verification.json)
  records 4,258 checksum-covered files and 692,252,059 bytes (excluding
  checksums.json), unchanged sources, inference-free replay and relocation.
  Access: `data/releases/generated-192-v1/` on this workstation. Compact
  [source manifests](artifacts/expanded-release-v1/source-manifests.json),
  [labels](artifacts/expanded-release-v1/prompt-labels.json),
  [comparison summaries](artifacts/expanded-release-v1/comparison-summary.json) and
  [coverage table](artifacts/expanded-release-v1/report.md) are committed; WAV bytes
  and the full portable package remain ignored outside Git.
- Ten focused tests and all 316 full-suite tests pass; `git diff --check` passes.
  Existing Starlette/librosa warnings remain; real CLAP emits its existing
  torch.meshgrid warning. Original frozen-plan validation still passes.

New release tests cover all 192 unique slots,
original output reuse, template provenance, compatible historical imports,
interruption/resume, missing pairs, failures, overlap/existing destinations,
checksums and portable report replay.

## Interpretation and limits

Prompt-derived labels are intent, separate from measurements and relative CLAP
coherence. All original role abstentions, unresolved label histories, semantic
states and null validation receipts remain intact. Key is unrequested. No categorical
quality threshold, independent accuracy, participant collection or classifier
promotion. The package is local only under ignored `data/releases/`; no audio
is uploaded or publicly redistributed. Upstream license references are in the
release design/package; no checkpoints or private access tokens are included.
