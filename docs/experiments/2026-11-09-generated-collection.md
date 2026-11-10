# Generated collection execution and audit

## State

Recorded TASK-032 collection observations; independent semantic validation pending.

## Updated

2026-11-09.

## Related records

[TASK-032](../tasks/TASK-032-synthetic-pilot.md),
[RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[generation pins](../design/audio-generation-v1.md),
[analysis policy](../design/generated-analysis-v1.md),
[frozen protocol](../evaluation/generated-audio-protocol-v1.md).

## Question and reproducibility context

Execute the frozen 48 attempts and inventory every terminal outcome and usable
original for later independent labeling. Branch `issue-62-collection-audit` starts
at roadmap head `1abad6d`; existing documentation reconciliation edits are preserved.
Generation/analysis implementations, protocol, plan, checkpoint and runtime locks
are unchanged. The existing primary bundle `data/generated/primary-v1` initially
contained 48 scheduled attempts, 96 records and no audio. Diagnostic bundles remain
separate. Both Python environments pass `uv pip check`; generator preflight checks
the pinned snapshot/source/runtime and one visible A6000. Analysis uses the existing
CLAP checkpoint and frozen encoder metadata in the repository `.venv`.

## Commands

Run from repository root. Generation uses the isolated runtime; `uv run` uses the
existing analysis environment. No environment sync or new model download is needed.

```sh
uv run python scripts/validate_generated_plan.py
uv run python scripts/generate_audio.py verify data/generated/primary-v1
uv pip check --python .venv-generation/bin/python
uv pip check --python .venv/bin/python
SNAPSHOT=data/models/stable-audio-3/hub/models--stabilityai--stable-audio-3-medium/snapshots/d4d3579395a8ac0df4ab13b5b1d7138ce7290f81
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv-generation/bin/python -u scripts/generate_audio.py run data/generated/primary-v1 --snapshot "$SNAPSHOT" --limit 48 > data/generated/primary-v1/run-collection.log 2>&1
CUDA_VISIBLE_DEVICES=0 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv-generation/bin/python -u scripts/generate_audio.py run data/generated/primary-v1 --snapshot "$SNAPSHOT" --limit 48 > data/generated/primary-v1/run-replay.log 2>&1
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python scripts/analyze_generated.py process data/generated/primary-v1 --cache data/generated/primary-analysis-cache-v1 --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt --device cpu > data/generated/primary-v1/analysis-first.log 2>&1
# Record manifest hash, repeat the same analysis into analysis-replay.log, compare hashes.
uv run python scripts/audit_generated_collection.py --bundle data/generated/primary-v1 --output docs/experiments/artifacts/generated-collection-v1/audit.json
uv run python scripts/generate_audio.py verify data/generated/primary-v1
uv run pytest tests/test_generated_collection_audit.py tests/test_generated_analysis.py tests/test_generation_runner.py -q
uv run pytest -q
git diff --check
```

Generation and analysis require exclusive bundle access. An initial overlapping
analysis invocation was refused by the writer lock before processing; it was rerun
after generation replay exited. This consumed no extra generation attempt.

## Outputs and observations

The [audit](artifacts/generated-collection-v1/audit.json) binds the final manifest,
frozen inputs, all attempt/request/event/audio references, generator provenance,
analysis evidence references, score vectors and latest labels. The audit verifies
hashes and decoded FLOAT PCM and rejects invalid/missing inventory or corrupt
files. `complete` requires all 48 terminal outcomes and descriptor/prediction
records for every usable original; failed analysis fields remain visible.
Requested attributes are separate from observations and labels. Byte duplicates
join complete specification families into connected analysis groups, including
nonduplicate family members, for later grouped sampling/splitting. All evidence
histories are retained rather than assigning chronological order to hashed IDs.

- All 48 attempts are usable terminal outcomes; zero generation/decode failures,
  interruptions, scheduled or running outcomes. Each role has 12 requests; each
  tempo has 16, each seed 24 and each timbre condition 24.
- All originals are finite stereo FLOAT WAV at 44,100 Hz, 441,000 frames and
  exactly ten seconds: 480 seconds total, no duration deviations.
- No byte duplicates; 24 specification-family analysis groups (two attempts each).
- 48 descriptor and 48 prediction records; zero descriptor-field or role failures.
  All five measured descriptor fields (including chroma) have complete coverage.
  Latest labels: 192 measurements and 144 unresolved role/key/instrument fields;
  zero independent, silver or eligible labels. All 48 role predictions abstain.
- First analysis has no cache hits. Replay has 48 descriptor and 48 role cache
  hits, zero failures, unchanged manifest and 1,008 records. Generation replay
  makes zero calls. [Execution evidence](artifacts/generated-collection-v1/execution.json)
  retains the per-attempt runtime observations and both replay reports.
- Final manifest SHA-256:
  `3a32e4e0d212a901f2bcabff8b8175cf93781f9238cd801942be924e8f977cff`.
  Frozen plan/protocol hashes match the original receipt.
- Read-only archive: 173,783,040 bytes; SHA-256
  `7137d7c0f6e8a8defb5bc85bb2b642b42e92f01114d2ed66603fb62ac8c4ea3c`.
  Extraction to a temporary root passes full bundle/PCM verification.
- Three new audit tests, 22 focused tests and 288 full-suite tests pass. Two
  existing Starlette/librosa warnings remain. Real CLAP initialization emits the
  existing torch.meshgrid warning. Whitespace and frozen-plan checks pass.
- Analysis versions: torch 2.5.1, transformers 4.51.3, laion-clap 1.1.6,
  numpy 1.26.4, librosa 0.11.0, soundfile 0.13.1, matching the pinned CLAP runtime.

## Interpretation and limits

Technical usability, numerical measurements and unconditional experimental role
abstention establish no musical correctness. All semantic dispositions remain
unassessed without independent reviews; accepted/uncertain/rejected counts are
explicitly zero. Unknown role/key/instrument fields and null validation receipts
are preserved. No classifier thresholds, silver promotion, production retrieval
API/schema changes, annotation acquisition or final validated release. TASK-035/037
own independent resources/labels and validation; TASK-034 owns release rights and
final release. No manuscript changes or LaTeX build.

Snapshot reproduction after analysis replay (fresh destination only):

```python
from pathlib import Path
import tarfile
import tempfile
from musa.retrieval.contracts import file_hash
from musa.generated.artifacts import load_bundle
from musa.generated.runner import verify_pcm
root = Path('data/generated/primary-v1')
sha = file_hash(root / 'manifest.json')
archive = Path('data/generated/snapshots') / f'primary-v1-{sha}.tar'
archive.parent.mkdir(parents=True, exist_ok=True)
assert not archive.exists()
with tarfile.open(archive, 'w') as stream:
    stream.add(root, arcname='primary-v1')
archive.chmod(0o444)
print(archive, file_hash(archive), archive.stat().st_size)
with tempfile.TemporaryDirectory() as temporary:
    with tarfile.open(archive) as stream:
        stream.extractall(temporary, filter='data')
    copied = Path(temporary) / 'primary-v1'
    assert file_hash(copied / 'manifest.json') == sha
    _, records = load_bundle(copied / 'manifest.json')
    verify_pcm(copied, records)
```

Run this Python with `uv run python`. The archive includes original audio, immutable
records/configurations, old/unreferenced objects and execution logs; the numerical
analysis cache remains separate. It is read-only locally with a published checksum,
not a claim of remote backup or filesystem-enforced write-once storage. The
[snapshot receipt](artifacts/generated-collection-v1/snapshot.json) records path,
checksum, size, permissions and extracted-bundle verification. Annotation work
should copy/extract this snapshot to a new working bundle rather than modify it.
