# Default simpler MOSS benchmark across A/B/D using both GPUs

## State

Operational default and two-GPU deployment verified; full exploratory benchmark
running. No preference result yet. Prior failures remain unchanged, final data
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
All150 ranked slots remain:97 ready memberships,28 input-limit,22 empty and3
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

All144 focused judging tests pass, covering defaults/legacy gates, device binding,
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
Final raw evidence, preference, device consistency, coverage and resource totals:
TODO after completion and independent recount.

## Limits

MOSS v2.0 failed two constructed positive cases; hardware/default selection does
not repair that finding. Preference measures descriptive sound relevance only,
not exact BPM/key compliance, which remains a separate automatic evaluation.
Unequal eligible coverage can affect strong-match yield. No held-out final query
is judged; no human observation, agreement claim, paid call, excluded-session
access or retrieval change. All outputs remain model-derived exploratory evidence.
