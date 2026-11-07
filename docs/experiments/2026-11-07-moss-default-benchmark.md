# Default simpler MOSS benchmark across A/B/D using both GPUs

## State

Completed exploratory benchmark: MOSS favors A under the frozen rule.
Operational default and two-GPU deployment verified. Prior failures remain unchanged, final data
quarantined, no human semantic accuracy claim.

## Updated

2026-11-07.

## Related records

[TASK-025](../tasks/TASK-025-moss-default-benchmark.md),
[frozen v2.1 policy](../evaluation/default-moss-benchmark-v2.1.md),
[previous diagnostics](2026-11-07-simple-relevance.md).

## Question and reproducibility context

The user selects simpler relevance as the default, requests MOSS on both GPUs,
and confirms preference should mean MOSS's label-derived comparison of A/B/D.
Use all ten existing development/pilot queries, preserving final quarantine.
This is an operational exploratory comparison, not a retroactive reliability go.

Implementation frozen at `425825b`, branch `task-025-moss-default-benchmark` from
unmerged PR #51 (`0789952`), preserving #49/#47/#42–#46 prerequisites. Pinned MOSS
weights/native source and `requirements/moss-structured.lock` unchanged; Torch
2.9.1, Transformers4.57.1, Python3.12.14, BF16/SDPA, greedy768, seed20261106,
whole mono16kHz <=30s waveforms, no offload/quantization. Prompt/labels unchanged
from v2.0. Runtime now binds explicitly to CUDA:0 or CUDA:1 and sets the current
CUDA device before loading; all model parameters must reside on that card.

## Inputs, scope and frozen aggregation

Source public pool identity `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.
All 150 ranked slots remain:97 ready memberships,28 input-limit,22 empty and3
split-overlap withheld slots. Deduplicate to91 query/audio judgments. Add ten
cross-GPU duplicates, one per query, on the opposite device:101 presentations.
Rank/system/membership never enter model prompts; one label serves every ranked
membership of the same query/audio. Original retrieval and split policies stay fixed.

Plan `5839a64d333fe99ecbd4153aec3751e18637761bd4d3a22e6fffef7e04ec5b63`
is sealed before model generation. Worker assignment is deterministic round-robin;
per-device configuration fingerprints and journal locations are immutable.
Compare strong-match yield over fixed top-five slots, then partial-match yield;
retain exact ties. Report per-query winners and coverage/exclusions. Unassessed
slots are not no-match labels, but remain in fixed denominators. Require at least
9/10 matching cross-device labels; incomplete/failed inference or unstable device
labels withhold preference. No forced winner when no useful relevance labels exist.

## Commands

Use the existing verified MOSS cache and isolated uv runtime:

```sh
export UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv
uv run --no-sync pytest tests/test_judge_*.py -q
uv run --no-sync python scripts/run_judges.py prepare
uv run --no-sync python scripts/run_judges.py run --max-new-per-worker 1
uv run --no-sync python scripts/run_judges.py run
```

The run command starts two independent subprocesses with the current locked
interpreter. Each loads one full MOSS replica on its selected GPU, handles its
assigned requests, then exits. No network service is installed. Preflight and
full-resume deployment wall durations are recorded separately in private output;
per-device generation/load sums measure work, not parallel elapsed duration.

## Verified deployment and observations

All 144 focused judging tests pass, covering defaults/legacy gates, device binding,
slot denominators, duplicates, exclusions, ties/partial tie-breaks, scheduling,
cache/resume, source/protocol/label tampering, final/metadata isolation and
independent raw aggregation. Original pool/audio/private-map hashes verify on
preparation and each controller/worker invocation.

First presentation on each GPU completes in one attempt. Actual runtime reports
`cuda:0` / `cuda:1` and NVIDIA RTX A6000; peak allocated bytes18,313,444,352 /
18,294,217,216. Generation8.707946 /8.671102 seconds. Parameter-placement assertions
pass before generation; no CPU/disk offload. `preflight.json` preserves first file
hashes and device-specific config identities. A live nvidia-smi snapshot confirms
both replicas resident concurrently (18,389 /18,073 MiB used).

Full run resumes those two completed presentations; no retry budgets reset.
All 101 presentations complete with valid labels, zero errors, missing work or
insufficient-evidence labels. Cross-device labels agree 10/10 (required >= 9/10).
Independent raw-response aggregation reproduces all 150 ranked slots and preference A.

| Configuration | Strong / fixed slots | Strong / assessed | No match | Unassessed | Unique / shared query wins |
| --- | --- | --- | --- | --- | --- |
| A: unconstrained dense | 20/50 | 20/36 | 16 | 14 | 5 / 5 |
| B: constraint-only, ID ordered | 7/50 | 7/33 | 26 | 17 | 0 / 4 |
| D: constrained dense + BM25 fusion | 12/50 | 12/28 | 16 | 22 | 0 / 4 |

No partial labels occurred. Shared wins include all-zero ties. Detailed per-query
labels and device resources are in the [generated report](artifacts/default-moss-benchmark-v2.1/summary.md).

| Configuration | Ready | Input limit | Empty | Split overlap withheld | Fixed slots |
| --- | --- | --- | --- | --- | --- |
| A | 36 | 13 | 0 | 1 | 50 |
| B | 33 | 5 | 11 | 1 | 50 |
| D | 28 | 10 | 11 | 1 | 50 |
| Total | 97 | 28 | 22 | 3 | 150 |

The two workers generate 53 and 48 responses. Parallel full-resume worker phase:
520.7888763649389 seconds; separate two-presentation preflight: 25.06393684190698
seconds. These exclude controller preparation/audit before process launch.
Each GPU peaks at 18,397,383,680 allocated bytes. Generation totals are
508.799 / 453.572 seconds; model loading is separate (11.083 / 10.973 seconds,
two cold starts per GPU). Input/output tokens total 34,701 / 3,666. API charge
is zero; total monetary cost is null because hardware/electricity are unmeasured.

Terminal resume exits successfully in 1.1676463799085468 worker-phase seconds,
changes none of the 101 manifest file hashes, preserves both preflight records,
and reproduces the saved summary exactly. No additional generation occurs.

Sanitized, sealed evidence: [raw benchmark](artifacts/default-moss-benchmark-v2.1/benchmark.json),
[verification](artifacts/default-moss-benchmark-v2.1/verification.json),
[deployment phases](artifacts/default-moss-benchmark-v2.1/deployment.json),
and [concurrent device snapshot](artifacts/default-moss-benchmark-v2.1/device-snapshot.csv).

```sh
uv run --no-sync python scripts/run_judges.py summarize --artifact docs/experiments/artifacts/default-moss-benchmark-v2.1/benchmark.json --report docs/experiments/artifacts/default-moss-benchmark-v2.1/summary.md
uv run --no-sync python scripts/run_judges.py verify docs/experiments/artifacts/default-moss-benchmark-v2.1/benchmark.json
uv run --no-sync python scripts/run_judges.py run
```

Delivery: [PR #53](https://github.com/valeesGB/MUSA/pull/53), ready for review,
open and unmerged; issue #52 remains open until merge.

## Limits

MOSS v2.0 failed two constructed positive cases; hardware/default selection does
not repair that finding. Preference measures descriptive sound relevance only,
not exact BPM/key compliance, which remains a separate automatic evaluation.
Unequal eligible coverage can affect strong-match yield. No held-out final query
is judged; no human observation, agreement claim, paid call, excluded-session
access or retrieval change. All outputs remain model-derived exploratory evidence.
