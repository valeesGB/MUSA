# Single-audio categorical relevance development diagnostic

## State

Frozen implementation and plans; native sequential Qwen/MOSS diagnostics running.
This follows the completed Qwen existing-task no-go, not a reinterpretation of it.
No final inference or validated natural-loop semantic accuracy is implied.

## Updated

2026-11-07.

## Related records

[TASK-024](../tasks/TASK-024-qwen-simple-judges.md),
[frozen v2.0 specification](../evaluation/simple-relevance-v2.md),
[Qwen existing-task result](2026-11-06-qwen-instruct-existing-task.md),
[draft PR #51](https://github.com/valeesGB/MUSA/pull/51).

## Question and reproducibility context

After testing Qwen on the existing three-dimension/pairwise task first, the user
requested making the task simpler. Can a direct single-audio semantic label avoid
unnecessary output/metadata complexity while preserving grounding diagnostics?

Source frozen at `4371cab`, after the full v1.6 outcome was saved in `bb737ce`.
Qwen uses pinned Instruct revision and `requirements/omni.lock`; MOSS uses its
unchanged pinned native source/weights and `requirements/moss-structured.lock`.
Both remain BF16/SDPA, seed20261106, 768-token native generation and no offload.
Source/package/CLI hashes, model identity, protocol and audio hashes are recorded
in separate task-bound configurations. No old 1–5 response is converted to a label.

## Inputs and frozen selection

Original public pool identity `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.
All 49 development units have eligible English descriptive text. Select 12 units
with one hash-ranked unit from each of the five original development queries,
then hash-ranked remaining units. No final query is submitted for judgment.

Per model: ordinary12, repeat10, ID-alias10, silence10, constructed-positive10,
constructed-negative10 =62 generations. Two corrupt-input and twenty metadata
checks add no provider requests. The native prompt contains only the descriptive
text and one waveform; IDs, presentation, paths, system/rank and reference labels
stay in the journal. Repeats and aliases generate independently despite identical
model inputs. Both models use identical natural-loop inventory and constructed
waveform hashes, verified across the two preparation environments.

Constructed controls are five steady sine tones and five intermittent pulse trains,
each queried with both the correct and opposite description. Query frequencies
are balanced across matching/nonmatching cases. Physical construction supplies
reference labels without human collection; these are not natural music labels.
Timestamp-free minimal float WAVs canonicalize signed zero, matching the existing
arithmetic-mean preprocessing. Unit checks caught that signed-zero byte difference
before any native v2.0 inference. Shared fixtures are sealed and never regenerated
or retuned between model families.

Frozen plan hashes: Qwen `0c93711d73b9eb123cae3233d5b220e3156a242d29e98672e856cadd96401848`;
MOSS `f4bbdf9632aa047a323ea55c329b12897fd6ea4c3d9cd8cd25bd838657bdf11e`.

## Commands

From repository root; complete Qwen native runs before starting MOSS native runs:

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync pytest tests/test_judge_*.py -q
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync pytest tests/test_judge_simple.py tests/test_judge_moss.py tests/test_judge_structured.py -q
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/simple_judges.py prepare --model qwen --base output/judges/simple-v2.0/qwen
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/simple_judges.py prepare --model moss --base output/judges/simple-v2.0/moss
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/simple_judges.py run --base output/judges/simple-v2.0/qwen --max-new 1
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/simple_judges.py run --base output/judges/simple-v2.0/qwen
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/simple_judges.py run --base output/judges/simple-v2.0/moss --max-new 1
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/simple_judges.py run --base output/judges/simple-v2.0/moss
```

Prepare the shared fixture corpus once; the second preparation verifies/reuses
its hashes. After the max-new1 process exits, `resume-before.json` records the
first presentation file digest; full runs resume it without generation.

## Outputs and observations

138 focused judging tests pass in the actual Omni environment; 33 focused
compatibility tests pass in MOSS. They cover selection/counts/strata, raw labels,
strict duplicate/extra-field rejection, missing/corrupt input and cached-input
tampering, byte identity, separate generation cache keys, bounded timeouts,
interrupted reservation/resume, unavailable-resource pending, final-split isolation,
fixture/protocol/response tampering, independent recount and constant/query-only
predictor rejection. No model outputs were used to tune this implementation.

Qwen first native presentation completes with a valid two-field response and
6.439731 generation seconds. Full Qwen diagnostic is running, then MOSS follows.
Complete counts, raw artifacts, independent gate results and resources: TODO.

## Interpretation and limits

These are development diagnostics on a narrower target. Exact categorical
repeat/alias consistency and constructed signal grounding cannot establish
style relevance, ranking accuracy, calibrated natural-loop labels or human
agreement. A passing diagnostic always records `semantic_validity:unvalidated`
and `final_authorized:false`. Independent matched real-loop labels and a fresh
held-out semantic validation remain TODO; no new collection is authorized here.

All failures/insufficient labels stay in denominators. Resource unavailability
and missing work remain pending. Unknown total monetary cost is null; local API
charge is zero, hardware/electricity unmeasured. No paid calls, retrieval changes,
excluded-session access, TASK-021, final inference or new human data.
