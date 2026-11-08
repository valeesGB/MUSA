# Precision-focused classifier confirmation v3

## State

Recorded predeclared reference confirmation. Three model/class pairs meet the
reference gate; generated-domain validity remains untested. Prior evidence retained.

## Updated

2026-11-08.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[prior v2 assessment](2026-11-08-classifier-presence-feasibility.md),
[v3 protocol](../../benchmarks/classifier-feasibility-v3/protocol.json),
[reference specification](../datasets/classifier-precision-references.md),
[strings access audit](../datasets/strings-reference-access.md),
[artifact inventory](../../benchmarks/classifier-feasibility-v3/README.md).

## Question and reproducibility context

The user approved a precision-focused piano/guitar follow-up after v2 showed
strong ranking but no complete acceptance. Current GitHub state checked before
work: issue #57 and PR #68 open, no reviews/comments, remote head `8d1df62` on
`issue-57-classifier-feasibility`, main base. Existing branch/PR retained.

V1 and v2 held-out scores are inspected; neither fits new thresholds or supports
new confirmation. The choice of piano/guitar and this new policy is informed by
v2 outcomes and is explicitly adaptive between versions, not an untouched original
hypothesis. Preserve both prior artifact bundles byte-for-byte. No six-target
substitution or production freeze.

V3 protocol committed at `c5a0775` before precision fitting or fresh inference.
Manifests, implementation and both models' thresholds committed at `de6100d`
before either fresh inference pass. Inference verifies frozen Git content before
model initialization, pinned weight bytes before deserialization, and exact
ordered native labels. Reuse v2 audited preprocessing/aggregation, same checkpoints,
CPU four threads and Python 3.12 `.venv-screening` with `requirements/screening.lock`.
The two inference passes overlap; timings are descriptive. No raw data/weights
are committed. No full generation/retrieval pilot or manuscript edits.

## Predeclared protocol and sample-size planning

Optimize development recall subject to >=20 positive predictions, point precision
>=0.95 and nominal Wilson 95% precision lower >=0.80. Search observed known-label
successful development scores plus 0/1. Ties prefer precision, then higher threshold.
If no candidate qualifies, abstain. Post-search development intervals are diagnostic,
not confidence guarantees. Use only v2 development references/scores.

Fresh references: 480 ten-second OpenMIC recordings, one per artist globally,
excluding every v2 artist/track/clip and all previous byte hashes. Each target has
120 explicit positives and 120 explicit negatives. Retain all six-target sparse
annotations; count only each recording's preassigned selection target in primary
metrics. Missing/ambiguous annotations remain unknown, never presumed absent.
Selection and quota rules were fixed before scores. No adaptive top-up is allowed.

Precision is standardized to the 50/50 reference mix, not deployment PPV. Derive a
precision lower bound from TPR lower and FPR upper: `TPR_L / (TPR_L + FPR_U)`.
Use one-sided Clopper-Pearson components at alpha `0.05/8` (four model/target pairs,
two bounds each); Bonferroni handles dependence between model predictions. This
uses the declared within-stratum sampling model and does not resolve crowd label
error or unknown deployment prevalence. Report nominal Wilson intervals as well,
but do not treat them as exact stratified-precision guarantees.

Confirm independently per model/class: complete 120/120 support, successful
inference, a fitted threshold, >=60 positive predictions, simultaneous standardized
precision lower >=0.80, recall lower >=0.60 and AP >=0.80. Preserve failures,
abstention and fixed denominators. Ranking excludes failed scores with coverage.
The unchanged v2 F1 thresholds are paired descriptive comparators on exactly the
same fresh scores; no held-out threshold optimization or best-model selection.

[Sample plan](../../benchmarks/classifier-feasibility-v3/sample-plan.json): under
illustrative TPR=0.80/FPR=0.04, standardized precision is 0.9524 and expected
predictions about 101 per target. Exact enumeration yields count/precision/recall
gate probability 0.978 at n=120 per stratum, versus 0.925 at n=100. These are
planning assumptions, not results; AP, development fit success, label errors and
domain shift are excluded. Four predeclared pairs remain in the multiplicity
family even if development abstains for one pair.

## Commands

From repository root, with the already verified OpenMIC archive in ignored data/:

```sh
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py planning
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py prepare
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py fit
# Commit protocol, heldout.json and thresholds.json before either inference call.
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py infer --model essentia
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py infer --model panns
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py summarize
uv run --python .venv-screening/bin/python --no-project python scripts/validate_precision_screen.py receipt
sha256sum --check benchmarks/classifier-feasibility-v3/previous.sha256
uv run --no-sync pytest tests -q
```

Preparation/fit/inference refuse to overwrite frozen evidence. Reproduce those
phases in a separate checkout/version. Offline summarize uses only saved evidence,
Python and scipy from the pinned screening environment; no audio, models or network.
[Strings audit](../datasets/strings-reference-access.md) owns its additional commands.

## Recorded development decisions

Essentia piano, Essentia guitar and PANNs piano have feasible thresholds. All three
are numerically identical to their v2 F1 thresholds; changing the objective alone
therefore produces no new operating point on these development data. This is an
observed outcome, not a reason to change constraints after fitting.

PANNs guitar abstains: no development candidate meets all precision/support
constraints. Retain its original F1 comparator and ranking diagnostics separately;
do not invent a valid precision threshold or lower support requirements.

## Independent reference results

Both models complete 480/480 fresh references without failures: 960 full native
vectors retained. [Full class report](../../benchmarks/classifier-feasibility-v3/metrics.md)
and [summary](../../benchmarks/classifier-feasibility-v3/summary.json) retain the
fixed thresholds, counts, bounds, ranking, coverage and descriptive comparators.

| Pair | TP / FP / FN | Precision / recall | Adjusted precision / recall lower | Disposition |
| --- | --- | --- | --- | --- |
| Essentia piano | 116 / 6 / 4 | 0.951 / 0.967 | 0.880 / 0.901 | Reference criteria met |
| Essentia guitar | 93 / 6 / 27 | 0.939 / 0.775 | 0.844 / 0.666 | Reference criteria met |
| PANNs piano | 117 / 10 / 3 | 0.921 / 0.975 | 0.845 / 0.914 | Reference criteria met |
| PANNs guitar | 0 / 0 / 120 | null / 0 | 0 / 0 | Development abstention |

AP/AUROC: Essentia piano 0.987/0.984, guitar 0.945/0.946;
PANNs piano 0.985/0.987, guitar 0.917/0.948. Primary known-label coverage is
240/240 per target by selection; unknown/non-primary co-annotations never change
these denominators. All 480 clips and all errors remain in each model ledger.

All three fitted thresholds are unchanged from v2 F1; their paired comparator
counts are therefore identical. The precision objective did not produce better
thresholds on this development set. Larger fresh reference evidence supports the
existing operating points under the new predeclared confirmation design; data
population and uncertainty method also differ from v2, so this is not a controlled
sample-size-only effect. Development precision >=0.95 is a fitting constraint,
not a claim that every fresh-set precision is >=0.95.

PANNs guitar's unchanged F1 comparator yields TP=98/FP=8/FN=22, precision 0.925,
recall 0.817 and adjusted lower bounds 0.831/0.713. It remains a descriptive
comparator, **not** a fitted precision-policy adoption. Do not promote this
post-observation result or relax development constraints to avoid abstention.

Descriptive CPU clip totals/medians: Essentia 493.557/0.950 s;
PANNs 112.695/0.235 s. Four threads per model, overlapping passes; decode/resample
included, initialization/serialization excluded. No controlled speed comparison.
[Run receipt](../../benchmarks/classifier-feasibility-v3/run.json) records source,
artifact/log hashes and the pinned environment.

Verification: 219 tests pass with two existing warnings. Replay is deterministic;
prior v1/v2 checksum preservation, native ledger completeness, fixed Git inputs,
model/source hashes, changed Markdown links and diff checks pass. This fresh set
is now inspected and cannot become development data for a claim of untouched reuse.
Delivery continues in PR #68, open and unmerged; issue #57 remains open.

## Strings source/access observations

The independent [MedleyDB audit](../datasets/strings-reference-access.md) obtains
public metadata/track lists and the verified sample. It finds eight official
string-section recording/artist groups; the public sample supplies no matching
positive recordings. Full audio requires owner access; no request was sent. Extra
metadata does not establish audio rights or support. Strings remains insufficient
evidence, with no solo violin/cello or MIDI-label substitution and no inference.

## Interpretation and next gate

This version tests reference-domain eligibility only. A passing class permits
preparing separate fixed-budget generated-domain listening validation. Independent
adjudicated presence labels are required; generation prompts and classifier
agreement are never ground truth. Generated-domain adoption, exclusivity and the
full six-target screen remain unvalidated. Any generation resources or independent
annotations not available must remain explicit blockers rather than fabricated
results. Bass, drums and synthesizer retain v2 findings; no new claims in v3.


## Generated-domain continuation and remaining resources

The three reference-eligible pairs may enter the [separate bounded diagnostic
plan](../evaluation/generated-presence-followup.md), with thresholds unchanged.
That reviewable plan defines a maximum of 24 attempts, blinded independent presence
judgments, adjudication, unknown handling and explicit limits; it is not a powered
production confirmation. It has no generated outcomes or claimed labels.

Repository inspection finds only CLAP/screening weights, no configured generation
runtime/checkpoint, and TASK-030 still planning-only. Two independent listeners and
an adjudicator are not recorded as available. The user was asked for generator and
listener availability while this reference report was completed. Do not fabricate
annotations, silently choose a generator or infer truth from requests. Until these
resources exist, generated-domain validation remains unperformed; the full pilot
and production threshold freeze remain disabled. This is a missing experimental
resource, not a request for repeated permission to run the completed reference work.
