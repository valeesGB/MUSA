# New open-weight judge development and requested source assessment

## State

Historical v1.3/v1.4 development observations and source audit. Neither of those configurations is
admitted to the reliability pilot. Resource/input limitations remain pending;
these are not measured musical-reliability no-go results.

## Updated

2026-11-06.

## Related records

[TASK-023](../tasks/TASK-023-open-audio-judges.md),
[candidates and primary sources](../evaluation/judge-open-candidates-v2.md),
[v1.3](../evaluation/judge-protocol-v1.3.md),
[v1.4](../evaluation/judge-protocol-v1.4.md),
[prior pilot](2026-11-06-judge-reliability-pilot.md).

## Question and reproducibility context

Can newer local open-weight models produce correctly bound whole-audio single
and joint two-candidate judgments before spending the frozen reliability pilot?
Also inspect the user-requested MOSS-Music, FIGMA and NVIDIA Audio Flamingo repos.

Branch `task-023-open-audio-judges` starts from unmerged PR #47 (`f35da72`), retaining
its #42–#46 dependencies. Qwen development v2 uses implementation `8d78366`.
MOSS development v1 uses that commit plus the MOSS adapter/configuration/runner
changes committed as `e8ea297`; exact source-file hashes, package versions, lock, protocol,
processed audio identities and raw outputs are embedded in the linked artifacts.
No core implementation changed after the MOSS development run.

Both models use the same first frozen development query (`listen-01`) and the
first one/two eligible candidates sorted by opaque ID. The original pool remains
unchanged; no pilot/final query is used for development. Cached terminal results
are immediately read back and compared for exact equality. Failed attempt budgets
are preserved rather than restarted.

Two RTX A6000 48 GiB GPUs, Linux, Python 3.12.14. Qwen uses the isolated
`requirements/omni.lock` (Torch 2.6.0, Transformers 5.6.0) with explicit two-GPU
BF16 balanced sharding, 40 GiB budgets and no CPU/disk offload. MOSS uses
`requirements/moss.lock` (Torch 2.9.1, Transformers 4.57.1), GPU 0, BF16/SDPA,
no offload. The prepare command verifies every weight shard against the pinned
Hugging Face LFS digest. Qwen: 16 shards / 63,440,997,640 bytes; MOSS:
18,105,036,640 bytes. MOSS additionally checks four unmodified official native
source files before importing them, with hashes bound in its runtime configuration.

## Commands

From the repository root (environment directories are local, ignored):

```sh
uv venv --python 3.12 /home/giacolees/.cache/musa-omni-venv
uv pip sync --python /home/giacolees/.cache/musa-omni-venv/bin/python requirements/omni.lock
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/prepare_open_judge.py --candidate qwen3-omni --output output/judges/open-audio-candidates/qwen3-omni/weights-verified.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/smoke_open_judge.py --protocol benchmarks/judges/v1.3 --device cuda:0,1 --output output/judges/open-audio-candidates/qwen3-omni/development-v2
uv venv --python 3.12 /home/giacolees/.cache/musa-moss-venv
uv pip sync --python /home/giacolees/.cache/musa-moss-venv/bin/python requirements/moss.lock
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/prepare_open_judge.py --candidate moss-music --output output/judges/open-audio-candidates/MOSS-Music-8B-Instruct/weights-verified.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/smoke_open_judge.py --protocol benchmarks/judges/v1.4 --device cuda:0 --output output/judges/open-audio-candidates/MOSS-Music-8B-Instruct/development-v1
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/export_open_judge_development.py output/judges/open-audio-candidates/MOSS-Music-8B-Instruct/development-v1 --output docs/experiments/artifacts/open-audio-judges/moss-development.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/export_open_judge_development.py output/judges/open-audio-candidates/qwen3-omni/development-v2 --output docs/experiments/artifacts/open-audio-judges/qwen3-development.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-judge-venv uv run --no-sync pytest tests/test_judge_*.py -q
```

Run the Qwen smoke at source `8d78366` to reproduce its configuration identity.
Adding the MOSS module deliberately changes the source-bound configuration;
current-source reruns must use a new output directory rather than overwrite v2.
Both smoke commands return exit 1 for failed acceptance. Exports verify manifest
seals, receipt/file hashes and configuration equality, then independently parse
raw responses without model inference. Exports remove private asset paths while
retaining their hashes. Artifact exports are deterministic.

## Outputs and observations

[Qwen artifact](artifacts/open-audio-judges/qwen3-development.json) and
[MOSS artifact](artifacts/open-audio-judges/moss-development.json) contain all six
raw generations/attempts, exact configs, errors, token counts and per-attempt
latencies. Each has a canonical digest and original manifest/receipt file hashes.

| Candidate / mode | Strict acceptance | Generations | Generation seconds | Input / output tokens |
| --- | --- | --- | --- | --- |
| Qwen pointwise | 1/1 valid | 1 | 146.795453 | 933 / 2204 |
| Qwen pairwise | 0/1 completed within deadline | 3 bounded timeouts | 180.067205, 180.010032, 180.029961 | 1051 each / see raw usage for each attempt |
| MOSS pointwise | 0/1 valid | 1 | 6.410254 | 949 / 186 |
| MOSS pairwise | 0/1 valid | 1 | 9.311462 | 1067 / 308 |

Displayed seconds are rounded descriptive values, not gate comparisons. Exact
values are in artifacts. Qwen's model load takes 12.272394 s separately; peak
allocated memory reaches 31,979,576,320 bytes on GPU 0 and 32,219,707,392 on GPU 1.
MOSS loads in 4.796168 s; peak allocated memory reaches 18,620,152,320 bytes on
GPU 0. Local API charge is zero; hardware/electricity/total monetary cost unknown
(null). No hosted requests occur in this follow-up.

Qwen produces one correctly bound final JSON object after its native reasoning
channel. Joint two-array preprocessing succeeds, but all three pairwise generations
hit the unchanged 180-second profile deadline. Preserve raw partial responses and
bounded failures. Its first development directory is retained separately: missing
vision dependencies caused runtime/resource errors before usable output. The
isolated lock adds the required vision dependencies; processor initialization now
precedes weight loading. V2 records the corrected setup, not discarded retries.

MOSS's official processor accepts two separate audio arrays with two explicit
spans. Weights initialize with no missing, unexpected or mismatched parameters.
Both generations finish promptly, yet use `supported` instead of the allowed
`rated`, omit required root fields, and the pairwise response also has invalid JSON
structure. No parser coerces these outputs. Exact terminal resume succeeds for all
four presentations, including failed outcomes. Neither candidate reaches the
pilot: scheduled pilot trials and reliability metrics are not generated or invented.

Source audit dispositions: FIGMA is a MuQ/E5 cosine retrieval model, with MIT
code and CC BY-NC 4.0 checkpoint declaration; it needs independent calibration and
a separate evaluation role. It is not an anchored 1–5 JSON judge. NVIDIA's original
AF3 path explicitly describes single-audio media processing; media-window lists
do not establish joint candidate support. Earlier native HF pair failures are
preserved. Step-Audio-R1's pinned config download returns `GatedRepoError`, so access
remains pending; no identity-sharing terms were accepted automatically.

## Verification and interpretation

117 focused judging tests pass in the existing judge environment. Additionally,
29 runtime/configuration/input tests pass in the isolated MOSS environment. Checks
cover native reasoning framing, strict metadata/JSON rejection, distinct native
audio spans, custom-source tampering, exact candidate/lock/config binding,
timeouts, missing/corrupt input, deterministic controls, repeat separation,
reversal mapping, threshold boundaries, receipt tampering, resume and final isolation.

Development format failures are not proof of poor musical understanding. Qwen
latency likewise does not establish unreliability. No new go receipt exists; the
prior empty shortlist continues to block final inference. Zero usable human
observations: no human agreement claim. No excluded session access, retrieval or
split changes, paid calls, TASK-021 or new human collection.

Proposed remediation, not executed: version a development-only constrained-output
profile for MOSS; or a longer-deadline/optimized native Qwen profile. Preserve these
failed profiles and require fresh development acceptance, then all original pilot
controls and thresholds. FIGMA remains a possible independent retrieval comparator;
Flamingo needs verified native joint input, and Step needs access before inference.

Delivery: [PR #49](https://github.com/valeesGB/MUSA/pull/49), ready for review, open/unmerged; issue #48 remains open until merge.

Subsequent user-authorized [v1.5 MOSS remediation](2026-11-06-moss-structured-judge.md) fixes schema compliance and completes a fresh reliability pilot with a no-go outcome. These v1.3/v1.4 observations remain unchanged.
