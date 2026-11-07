# Single-audio categorical relevance development diagnostic

## State

Recorded completed sequential Qwen/MOSS diagnostics on frozen v2.0. Both finish
without execution errors but each fails one diagnostic gate. This follows the
completed Qwen existing-task no-go; no old result is reinterpreted. Natural-loop
semantic validity remains unvalidated and final inference unauthorized.

## Updated

2026-11-07.

## Related records

[TASK-024](../tasks/TASK-024-qwen-simple-judges.md),
[frozen v2.0 specification](../evaluation/simple-relevance-v2.md),
[Qwen existing-task result](2026-11-06-qwen-instruct-existing-task.md),
[PR #51](https://github.com/valeesGB/MUSA/pull/51).

## Question and reproducibility context

After testing Qwen on the existing three-dimension/pairwise task first, the user
requested making the task simpler. Can a direct single-audio semantic label avoid
unnecessary output/metadata complexity while preserving grounding diagnostics?

Source frozen at `4371cab`, after the full v1.6 outcome was saved in `bb737ce`.
Qwen uses pinned Instruct revision and `requirements/omni.lock`; MOSS uses its
unchanged pinned native source/weights and `requirements/moss-structured.lock`.
Both remain BF16/SDPA, seed 20261106, 768-token native generation and no offload.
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
predictor rejection. No v2.0 model outputs were used to tune the frozen implementation.

All 62/62 native responses per model are schema-valid in one attempt, with zero
terminal errors, missing work or unavailable resources. Both have 12/12 real
rated labels, 10/10 repeat agreement, 10/10 ID invariance, 10/10 constructed-negative
correctness, corruption 2/2 and leakage 20/20. Neither emits insufficient evidence
on the 12 real units. All comparisons use exact fractions, not rounded percentages.

| Check | Qwen Instruct | MOSS Instruct | Threshold |
| --- | --- | --- | --- |
| Real-label coverage | 12/12 pass | 12/12 pass | >=0.9 |
| Ordinary errors | 0/12 pass | 0/12 pass | <=0.05 |
| Exact repeat labels | 10/10 pass | 10/10 pass | >=0.9 |
| ID-alias invariance | 10/10 pass | 10/10 pass | >=0.9 |
| Silence | 8/10 fail | 10/10 pass | >=0.9 |
| Constructed positives | 10/10 pass | 8/10 fail | >=0.9 |
| Constructed negatives | 10/10 pass | 10/10 pass | >=0.9 |
| Corruption | 2/2 pass | 2/2 pass | 1.0 |
| Metadata leakage | 20/20 pass | 20/20 pass | 1.0 |

Both decisions are **diagnostic-fail**. Qwen falsely labels silence as a strong
match for the cinematic-drone description in two presentations. MOSS labels one
nonzero pulse train and one nonzero steady tone as no-match, explicitly describing
them as silence. The independent verifier reconstructs all eleven clean waveform
hashes from the public recipe; the controls contain the intended physical signals.
No model, prompt, grammar or threshold changes follow these outcomes.

[Qwen raw artifact](artifacts/simple-relevance-v2/qwen.json),
[MOSS raw artifact](artifacts/simple-relevance-v2/moss.json), and
[generated comparison](artifacts/simple-relevance-v2/summary.md) retain exact
configuration/plan/file hashes, all 124 unmodified responses, labels and usage.
The models assign the same label on 6/12 natural-loop units; this label overlap
establishes no accuracy, semantic validity or human agreement. Both language
backbones are Qwen-derived; neither supplies an independent reference judgment. Their real distributions (Qwen:
11 strong/1 no-match; MOSS:5 strong/7 no-match) cannot establish which is correct.

Silence presentations span four distinct development descriptions (counts4,2,2,2),
so duplicate prompt/waveform conditions exist. These are presentation counters,
not ten independent natural examples. Constructed controls cover two physical
sound types with five variants each, not general musical semantics.

Independent artifact analysis verifies 62 raw responses and nine gates per model,
and reconstructs eleven clean fixture hashes plus two corrupt fixtures without
private audio paths. Full terminal CLI resume changes none of either model's 62
manifests, including the initially stopped presentation. Summary recomputation is
identical and input/output token sums independently match raw usage.
[Qwen verification](artifacts/simple-relevance-v2/qwen-verification.json),
[MOSS verification](artifacts/simple-relevance-v2/moss-verification.json).
All artifacts explicitly prohibit final inference.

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

## Measured resources and post-run reproduction

qwen: 62 known attempts / 0 unknown attempts; 16904 input and 1606 output tokens. Generation 463.716592 s, format setup 5.831438 s, model load 28.117044 s, adapter excluding load 478.618783 s. API charge 0, total monetary cost null (hardware/electricity unmeasured). Config `71a1d3b61877358c4caaac4d98c1ec2069fd6a465e1f5fc880d5ced4918707ff`.

moss: 62 known attempts / 0 unknown attempts; 17678 input and 2156 output tokens. Generation 557.466146 s, format setup 16.647133 s, model load 10.423254 s, adapter excluding load 578.784189 s. API charge 0, total monetary cost null (hardware/electricity unmeasured). Config `7aa86db819b485faef80f730c2a35683f4e67dc3dbc164f1bbb2eb7a4c3803cd`.

Per-presentation memory and original native load-map metadata remain in raw
usage; Qwen's load map retains the deleted talker entries as described in the
existing-task record. Loading is counted separately, including both stopped and
resumed processes. This diagnostic uses a different cohort/target from the old
pilot; runtime or label rates are not an accuracy improvement comparison.

```sh
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/simple_judges.py summarize --base output/judges/simple-v2.0/qwen --artifact docs/experiments/artifacts/simple-relevance-v2/qwen.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-omni-venv uv run --no-sync python scripts/simple_judges.py verify docs/experiments/artifacts/simple-relevance-v2/qwen.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/simple_judges.py summarize --base output/judges/simple-v2.0/moss --artifact docs/experiments/artifacts/simple-relevance-v2/moss.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/simple_judges.py verify docs/experiments/artifacts/simple-relevance-v2/moss.json
UV_PROJECT_ENVIRONMENT=/home/giacolees/.cache/musa-moss-venv uv run --no-sync python scripts/simple_judges.py report docs/experiments/artifacts/simple-relevance-v2/qwen.json docs/experiments/artifacts/simple-relevance-v2/moss.json --output docs/experiments/artifacts/simple-relevance-v2/summary.md
```

Re-run each model's full execution command after completion and compare SHA-256
maps of all 62 manifests; compare `resume-before.json` for the first presentation.
The published verification records retain these maps and assertions. Rerunning
summary/export/report produces byte-identical artifacts without generation.

## Next work, not executed

A versioned pipeline could reject exactly digital-silent inputs deterministically
before querying a model. That would be an input-validation change, not evidence
that Qwen learned silence detection; preserve this diagnostic failure and validate
any revised pipeline separately. MOSS's nonzero-signal misses also remain recorded.
A simpler contract improves observed development consistency but does not supply
independent natural-loop reference labels. No broader relevance adoption or
TASK-021 is implied by completion of TASK-024.

Delivery: [PR #51](https://github.com/valeesGB/MUSA/pull/51), ready for review, open/unmerged against main; issue #50 remains open until merge.
