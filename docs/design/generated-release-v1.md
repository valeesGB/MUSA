# Expanded generated-audio local release v1

## State

Implemented TASK-034 release tooling. Measurements and checks are recorded in the
[experiment](../experiments/2026-11-09-expanded-release.md).

## Updated

2026-11-09.

## Related records

[TASK-034](../tasks/TASK-034-synthetic-report.md),
[generator](audio-generation-v1.md), [coherence](prompt-coherence-v1.md),
[expansion freeze](../../benchmarks/generated-expansion-v1/freeze.json).

## Collection and identity

The original 48 requests remain unchanged: template A, seeds 42/43. The expansion
contains 144 requests: A/44–45 plus B/42–45 for every original musical condition.
`family_id` remains the musical condition (role, tempo, timbre); `prompt_template`
is a separate request field defaulting to A for historical records. Attempt and
sample IDs remain collection-specific. Never join sources using attempt ID alone.
The combined matrix has 192 unique condition/template/seed slots, 96 matched
A/B pairs and 48 four-seed groups. Timbre condition A/B is unrelated to prompt
phrasing A/B. Exact alternative wording is preserved in the initialized immutable
request records and the expansion prompt catalog; no output-selected prompts.
Original A wording is unchanged, including its duration supplied through the
existing ten-second generator control. B also states ten seconds in text.

The v1 bundle accepts only the original or separately pinned expansion plan hash,
with the original protocol hash. Existing record-bundle and inventory APIs remain
available. The frozen original plan/protocol bytes and receipt are unchanged.
The expansion freeze records original-plan provenance and its own plan hash.
All generation uses existing checkpoint/runtime/eight-step controls and one A6000.
No retries, replacements, tuning, classifier promotion or annotation acquisition.

## Reporting and portable packaging

`uv run python -m scripts.release_generated build --help` lists package inputs.
`verify` checks the exact checksum inventory, imports both copied bundles,
verifies PCM and replays the combined report from saved evidence without inference.
Use a fresh destination, disjoint from every source. Existing destinations and
ancestor/descendant overlaps are rejected before writing. A receipt belongs outside
the package. Packaging copies only manifest-bound bundle dependencies, frozen
inputs, saved timbre evidence, per-source technical/coherence reports, combined
report, prompt labels and implementation checksums. No checkpoint, cache,
credentials, listening files or unrelated unreferenced objects are copied.

Audio paths are relative; WAV bytes and source manifests are copied unchanged.
Original unresolved label histories, unconditional role abstention and null
validation receipts remain in the source bundles. Prompt labels are separate.
Technical yield and field coverage are tabulated by role, BPM, timbre, template
and seed. Matched comparisons retain each side's availability, margins/ranks and
B-minus-A deviations; missing comparisons have null differences. Full attempt
rows retain half/double tempo targets, signed/relative deviations and exact ties.
Seed groups retain every seed and descriptive summaries; no quality thresholds,
independent accuracy claims or significance tests are introduced.

## Access and terms

The local package lives under ignored `data/releases/`; it is not uploaded or
published with the PR. Copy the directory to relocate it, then run the verifier
from this MUSA revision with its existing analysis environment. The package contains
no model weights. Runtime pins and exact commands are in the experiment and
linked generator/coherence designs. Upstream terms remain authoritative:
[Stable Audio license](https://huggingface.co/stabilityai/stable-audio-3-medium/blob/d4d3579395a8ac0df4ab13b5b1d7138ce7290f81/LICENSE.md),
[Gemma terms](https://huggingface.co/stabilityai/stable-audio-3-medium/blob/d4d3579395a8ac0df4ab13b5b1d7138ce7290f81/LICENSE_GEMMA.md),
[CLAP source](https://github.com/LAION-AI/CLAP/tree/1fd4c37df5ffbfcfbad5415c170bc66cf94c9994).
This is local research packaging; it grants no new redistribution license.
