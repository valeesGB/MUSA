# FSLD validation of aggregated classifier role scores

## State

Recorded role assessment: the current raw-sum mapping does not meet validation
criteria for any of the four tested MUSA roles. Native failure isolation corrected;
all initial attempts preserved, with mapping/acceptance unchanged.

## Updated

2026-11-08.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[score-sum design](../design/classifier-role-score-sums.md),
[reference specification](../datasets/fsld-role-validation.md),
[protocol/artifacts](../../benchmarks/classifier-role-validation-v1/README.md),
[FSLD audit](2026-11-05-fsld-catalog-audit.md),
[source semantics](../literature/fsld-2020.md).

## Question and reproducibility context

The user requested semantic validation after functional summation checks. Current
GitHub readback: PR #68 and issue #57 open, branch `issue-57-classifier-feasibility`,
head `d74d27e`, unmerged. Existing branch/PR retained. No generator, retrieval
rerun, catalog relabeling or manuscript edits.

Protocol committed at `f138d75` before any FSLD classifier inference. References,
mapping and implementation frozen at `9978285` before development inference.
Recovery fix and preserved initial attempt committed at `07fe817` before the
corrected development pass. Corrected development thresholds committed at `d3ea5e7` before held-out inference. Existing Essentia checkpoint/label/patch settings and exact raw-sum
mapping remain unchanged; no old instrument threshold is inherited.

Preparation uses the regular uv environment for pandas/pyarrow audit tables;
inference and statistics use pinned `.venv-screening`/`requirements/screening.lock`,
with the local project installed without changing dependencies. Source receipts
record package and input hashes. CPU four threads, sequential development/held-out;
raw native warnings remain in ignored logs.

## Predeclared validation

The [protocol](../../benchmarks/classifier-role-validation-v1/protocol.json) owns
selection, mappings, metrics and acceptance. 339 whole FSLD WAV references pass the
existing conservative role eligibility policy and selected raw annotation/hash
cross-checks. Split uploader/duplicate-byte components before score-blind bounded
sampling: 163 development and 176 held-out; no cross-split group/audio overlap.
Reference roles are bass, percussion→drums, chords→keys and melody→lead, with
complete explicit role flags. Single annotators and source label error remain limits.

Fit separate raw-sum thresholds by maximum development F1; higher threshold ties.
Candidate scores include values above one, zero and an all-abstain value above the
group's theoretical maximum. No positive/negative support means no fitted threshold.
Do not modify group memberships or tune on held-out results. Raw four-role argmax
is separately reported as a group-size-bias diagnostic, not a production rule.

Report class-specific P/R/F1, AP/AUROC, support/groups, inference and prediction
coverage, failures and uncertainty. Uploader-component cluster bootstrap uses
10,000 draws, seed 20261108, nominal 95% P/R intervals and lower quantile 0.05/8
for four roles/two endpoints. Undefined bootstrap fractions count as zero for lower
bounds. This supplies approximate cluster uncertainty, not exact finite-sample
simultaneous confidence or annotation correctness.

Reference eligibility requires, per role: at least 20 positives and 15 positive
and 15 negative groups per split, complete successful inference, at least 20 held-out
positive predictions, adjusted P lower >=0.80, R lower >=0.60 and AP >=0.80.
A failure of one gate is not general classifier incapability. Precision depends
on this selected class mix, not unknown deployment prevalence. Vocal has no positive
support; fx/other remain unsupported nulls. No generated-domain eligibility follows.

## Commands

```sh
uv run --no-sync python scripts/validate_classifier_roles.py prepare
# Commit protocol, mapping and both manifests before development inference.
uv run --python .venv-screening/bin/python --no-project python scripts/validate_classifier_roles.py infer --split development
# Commit corrected development ledger and thresholds before held-out inference.
uv run --python .venv-screening/bin/python --no-project python scripts/validate_classifier_roles.py infer --split heldout
uv run --python .venv-screening/bin/python --no-project python scripts/validate_classifier_roles.py summarize
uv run --python .venv-screening/bin/python --no-project python scripts/validate_classifier_roles.py receipt
sha256sum --check benchmarks/classifier-role-validation-v1/previous.sha256
uv run --no-sync pytest tests -q
```

Use a new checkout/version for preparation/inference replay; saved evidence is never
overwritten. Offline metric replay requires saved ledgers and pinned numpy, not
audio/model loading/network. Actual inference logs live under ignored
`data/processed/role-validation-{development,heldout}.log`.

## Preserved initial attempt and native recovery

The first pass returned 40 successes, then a 0.484-second loop (`fsld:113625`)
triggered a fixed-batch reshape error (1280 values instead of 81920). The reused
native graph remained in a failed state; that clip and the remaining 122 attempts
failed (123 failures total).
[Initial ledger](../../benchmarks/classifier-role-validation-v1/development-initial-attempt.json)
and its unused initial threshold output are preserved. These failures are not
classification mistakes and those provisional thresholds never reach held-out.

A bounded [recovery diagnostic](../../benchmarks/classifier-role-validation-v1/recovery-diagnostic.json)
reproduces the short-clip error and the next 14.769-second clip's error on the
same graph. A freshly created model successfully processes that identical next clip.
The corrected runner therefore recreates native model state **before the next
clip after an exception**. It never retries, drops, pads or silently replaces the
failed clip. Native settings, source labels, mapping, splits, threshold rule and
acceptance criteria are unchanged. A fake stateful-model test verifies that failure
is retained while subsequent clips recover. All attempts remain in the artifacts.

The corrected development pass yields 161/163 successful outputs. The genuine
failures are `fsld:113625` (0.484 s) and `fsld:113623` (0.966 s). All 40 originally
successful native vectors replay exactly. Development thresholds are bass 0.30094,
drums 0.44641, keys 0.24150 and lead 0.10596; exact values are frozen in the ledger.

The corrected development pass is a diagnostic runner repair on development data,
not held-out tuning. Any remaining genuine short-clip failures still count against
coverage and recall, and prevent the strict complete-inference adoption gate.

## Corrected development and held-out observations

Corrected inference succeeds on 161/163 development and 175/176 held-out clips,
336/339 total. The held-out failure is `fsld:337765` (0.857 s), with the same native
fixed-batch reshape error; subsequent clips recover. Every failure retains its
annotation and fixed denominator. [Per-role report](../../benchmarks/classifier-role-validation-v1/metrics.md)
and [full summary](../../benchmarks/classifier-role-validation-v1/summary.json)
retain all counts, intervals, support, coverage and acceptance checks.

| Role | Held-out TP / FP / FN | Precision / recall | AP / AUROC | Adjusted P / R lower |
| --- | --- | --- | --- | --- |
| bass | 20 / 68 / 12 | 0.227 / 0.625 | 0.242 / 0.640 | 0.111 / 0.383 |
| drums | 36 / 27 / 14 | 0.571 / 0.720 | 0.608 / 0.804 | 0.380 / 0.556 |
| keys | 43 / 128 / 1 | 0.251 / 0.977 | 0.294 / 0.452 | 0.155 / 0.904 |
| lead | 50 / 125 / 0 | 0.286 / 1.000 | 0.273 / 0.489 | 0.189 / 1.000 |

**No tested role meets the predeclared annotated-reference gate.** All roles have
sufficient declared support but fail precision and AP criteria independently of the
inference-completeness failure. Bass/drums also miss the adjusted recall gate.
Thus the negative assessment is not solely an artifact of the three unscorable
short loops. Drums shows useful ranking separation, but its fixed-threshold precision
and uncertainty do not justify screening. Keys/lead rank poorly; near-universal
positive decisions explain their high recall: keys predicts 171/176 and lead 175/176.
Vocal has no positive support; fx/other remain unsupported null outputs.

Separate raw argmax diagnostic: development accuracy 0.233, macro F1 0.196;
held-out accuracy 40/176 = 0.227, macro F1 0.172. The confusion below counts every
held-out reference, including one native failure; it is not a production rule.

| True role | Pred bass | Pred drums | Pred keys | Pred lead | Failure |
| --- | --- | --- | --- | --- | --- |
| bass | 0 | 0 | 22 | 9 | 1 |
| drums | 0 | 5 | 35 | 10 | 0 |
| keys | 0 | 0 | 25 | 19 | 0 |
| lead | 0 | 0 | 40 | 10 | 0 |

Descriptive corrected-pass CPU clip totals/medians: development 155.556/0.945 s;
held-out 169.425/0.948 s. Decode/resampling and recovery costs are included,
initial model setup and ledger serialization excluded. These are not controlled
architecture/runtime comparisons. [Run receipt](../../benchmarks/classifier-role-validation-v1/run.json)
binds package versions, code/artifact/log hashes and final evidence.

243 tests pass with two existing warnings. Deterministic offline summary/report
replay, original source/mapping preservation, complete ledgers, group/byte split
checks, source/model hashes, local Markdown targets and diff checks pass. Group
support is explicit; 118/163 development and 130/176 held-out clips have only one
source annotation. Agreement on this selection is not independent acoustic truth.
No mapping/threshold retuning follows these outcomes. All held-out role scores are
now inspected; future confirmation needs untouched groups and a new version.
Delivery continues in PR #68, open and unmerged; issue #57 remains open.

## Interpretation and limits

This evaluates annotation agreement on selected, mostly single-annotated loops;
it does not independently adjudicate musical truth. Functional roles do not follow
from instrument identity: synth bass, guitar chords and keyboard melody remain
important counterexamples. Source grouping/uncertainty handles observed uploader
relationships but cannot prove independence across recordings/accounts or training
collections. Existing score/calibration and generated-domain gates remain unchanged.
All prior feasibility/summation artifacts remain immutable; no full pilot is enabled.


## Decision and next work

Retain the numerically correct raw-sum adapter as an experimental representation,
but **do not adopt its current family mapping as a validated MUSA role classifier**.
The prior piano/guitar instrument-presence findings remain unchanged; they do not
validate chords/melody roles. This result concerns the frozen mapping, native
checkpoints and selected source-reference population, not every possible classifier
or role model. Data/annotation domain effects and family-versus-function mismatch
remain plausible limitations rather than individually isolated causal explanations.

A future role-aware model or calibrated mapping needs a separate predeclared
study with genuinely untouched uploader/recording groups and appropriate role
labels. Do not tune this mapping on inspected held-out outcomes or silently reuse
instrument-presence thresholds. Short-clip handling additionally requires a new
explicit preprocessing validation before adopting a complete-coverage pipeline.
Production defaults, FSLD catalogs and the full generation/retrieval pilot remain
unchanged. Preserve all negative findings and the native failure evidence.
