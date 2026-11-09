# Classifier score sums for MUSA roles

## State

Implemented experimental output adapter, requested by the user. Numerical summation
is verified. The subsequent [FSLD assessment](../experiments/2026-11-08-fsld-role-score-validation.md)
does not validate the current family mapping for any tested role; it remains
experimental and supplies no production screening decisions. The intended
replacement architecture is the [benchmark-aligned v2 design](benchmark-classifiers-v2.md);
this legacy adapter/API and all evidence are preserved.

## Updated

2026-11-08.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[retrieval contract](retrieval-contracts-v1.md),
[verification](../experiments/2026-11-08-classifier-role-score-sums.md),
[versioned mapping](../../src/musa/screening/essentia_roles_v1.json),
[FSLD annotation audit](../experiments/2026-11-05-fsld-catalog-audit.md).

## Transformation

For role `r`, output `score[r] = sum(native_score[label] for label in mapping[r])`.
Native scores come from the existing 40-output Essentia multilabel head; aggregation
matches labels by name, so vocabulary order cannot silently change the mapping.
Every configured label must be present; missing labels are errors, not zero scores.
The adapter does not retrain the head or change model inference/patch aggregation.

The user requested raw sums. Preserve native scores and individual contributions;
apply no clipping, softmax, group-size normalization, threshold, forced winner or
residual `1 - sum(...)`. Native sigmoid labels overlap: `guitar` and `electricguitar`
can both score highly. Their sum is not a union probability, and larger groups can
have larger totals simply because they contain more labels. Existing single-label
thresholds and reference eligibility do not transfer to these sums.

## Default instrument-family proxy profile

This default is an implementation choice offered for review, not an assertion
that FSLD role semantics equal instrument identities. Use `--mapping` to supply a reviewed, versioned alternative, including explicit
shared contributions for pitched instruments where appropriate.

| Output role | Native subclasses summed | Maximum raw sum |
| --- | --- | --- |
| bass | acousticbassguitar, bass, doublebass | 3 |
| drums | bongo, drummachine, drums, percussion | 4 |
| keys | accordion, electricpiano, keyboard, organ, pad, piano, pipeorgan, rhodes, synthesizer | 9 |
| lead | acousticguitar, brass, cello, clarinet, classicalguitar, electricguitar, flute, guitar, harmonica, harp, horn, oboe, saxophone, strings, trombone, trumpet, viola, violin | 18 |
| vocal | voice | 1 |
| fx | No equivalent group; null | Unsupported |
| other | No equivalent group; null | Unsupported |

`beat`, `bell`, `computer`, `orchestra` and `sampler` remain explicitly unmapped,
with their native scores retained. No remainder class is invented.

MUSA's structured retrieval filters use bass/drums/keys/lead; the full FSLD catalog
also contains vocal/fx/other. This adapter exposes all seven without modifying
retrieval contracts or catalog labels. FSLD maps chords→keys and melody→lead;
a guitar can play chords, a keyboard can play melody, and a synth can play bass.
Consequently the default family sums cannot certify these musical roles. Custom
profiles may explicitly share a label across roles; duplicates within one role
are rejected to prevent accidental double counting. Parent/child native labels
still overlap even when a profile is disjoint by label name.

## API and export

```python
from musa.screening import aggregate_role_scores

result = aggregate_role_scores(vocabulary, native_scores)
role_scores = result["role_scores"]
# result also includes per-subclass contributions, unmapped scores and mapping hash.
```

An explicit native failure (`scores=None`, nonblank error) propagates null role
scores; it never becomes apparent absence. Successful defined groups with all-zero
native values yield zero; unsupported empty groups remain null. Nonfinite,
out-of-range, boolean, malformed-length and duplicate-vocabulary inputs are rejected.

Export a saved ledger without new inference:

```sh
uv run --no-sync python scripts/aggregate_classifier_roles.py \
  --input benchmarks/classifier-feasibility-v3/essentia-heldout.json \
  --output data/processed/essentia-musa-role-sums-v1.json
```

The output must be a new file; source/evidence files are never overwritten. The
export preserves every native record and separates native provenance from the
new mapping snapshot/hash. A custom mapping JSON uses the same schema and must
explicitly declare all seven roles; default keys/lead family assignments can be
changed without changing native inference. Results explicitly state
`validated_for_musa_roles=false`; there are no automatic role decisions.

## End-to-end verification

The isolated screening environment must have the local package installed before
using the adapter; install it without changing pinned model dependencies:

```sh
uv pip install --python .venv-screening/bin/python --no-deps -e .
uv run --python .venv-screening/bin/python --no-project python scripts/verify_classifier_role_scores.py --live
```

The verifier exercises real CLI export/failure paths, independently sums native
columns with NumPy and optionally replays three existing audio clips through the
pinned model. Omit `--live` for saved-score verification without audio/model loading.
Its functional result does not validate the role mapping or choose thresholds.

## Role-validation outcome and next work

The [frozen FSLD role assessment](../experiments/2026-11-08-fsld-role-score-validation.md)
finds weak precision for all four primary roles and poor keys/lead ranking. Preserve
the raw-sum API, but do not equate it with a validated role classifier or promote
its fitted experimental thresholds. Native short-clip errors and all initial/
corrected attempts are retained. Prior instrument-presence validation does not
transfer to musical roles.


Before adopting role thresholds, predeclare a separate evaluation against suitable
role annotations, with provenance eligibility, grouped development/untouched
confirmation, unknown/error handling and coverage. Existing inspected instrument
reference sets do not validate role semantics. No full FSLD relabeling, retrieval
experiment, generator run or production threshold change is part of this adapter.
