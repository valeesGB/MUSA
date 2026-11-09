# Generated-audio protocol v1

## State

Proposed protocol, started under TASK-028 on 2026-11-09. The user selected a
48-attempt proposal and confirmed independent labeling resources are not yet
confirmed. This document freezes no classifier-quality policy and authorizes no
label collection. Final protocol acceptance remains pending resource confirmation.
The accompanying attempt plan is a concrete proposal for review, not generated data.

## Updated

2026-11-09.

## Related records

[TASK-028 / #58](../tasks/TASK-028-synthetic-protocol.md),
[RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[classifier interface](../design/benchmark-classifiers-v2.md),
[attempt plan](../../benchmarks/generated-v1/attempt-plan.json),
[evaluation index](index.md).

## Fixed-attempt proposal

Plan 48 attempts: four role intents × three requested tempos (80, 110, 140 BPM)
× two timbre conditions per role × two seeds (42, 43). Duration is 10 seconds
per attempt, or 480 requested audio seconds total. These values are experimental
design choices, not claims about achievable tempo, duration or generator quality.
Tempo, duration and timbre choices are proposed until this protocol is accepted.

| Role intent | Function requested | Timbre condition A | Timbre condition B |
| --- | --- | --- | --- |
| bass | low-pitched bass foundation | electric bass | synthesized bass |
| drums | rhythmic percussion part | acoustic drum kit | electronic drum kit |
| keys | chordal harmonic accompaniment | piano | synthesizer pad |
| lead | main lead melody | electric guitar | monophonic synthesizer |

Request one instrumental part, no vocals, at the specified tempo and duration.
These are generation instructions only. A guitar may accompany chords; a piano
may play a lead. Instrument words never supply role labels. Requested key is
unspecified; neither generator prompts nor chroma imply a key annotation.

Canonical plan order is bass/drums/keys/lead, ascending tempo, A/B timbre, ascending
seed. `attempt_id` identifies a scheduled operation, not a synthetic Sample ID.
TASK-029 defines source-aware sample identity and its relation to attempts; never
use fake FSLD IDs. Source identity must not depend solely on audio content.

TASK-030 must pin the generator/checkpoint, license/access, dependency lock,
configuration, device and exact prompt serialization before the first production
attempt. It must demonstrate support for this plan, including seed/duration
controls, or return a proposed protocol amendment before execution. No generator
is selected by this document. Provider charges/access remain unapproved/unconfirmed.

## Attempt ledger, technical failures and replay

Create all 48 scheduled ledger rows before generation. Retain request text,
structured intent, plan hash, generator provenance, seed and every execution event.
States distinguish scheduled, running, technically usable, generation failure and
decode failure. Capture failure stage/reason and output/audio hashes when available.
An attempt is technically usable only when audio decodes to nonempty finite PCM
with a valid sample rate/channel count; record source duration and any deviation
from requested duration rather than relabeling or silently cropping the source.

Do not replace failures or add extra seeds to fill a successful-label quota.
Restart an interrupted run by verifying the ledger and existing byte hashes.
A completed success or completed failure is terminal for this fixed plan. A crash
before any durable result may resume the same operation only when idempotent
recovery is available; otherwise preserve the uncertain attempt and do not silently
submit another generation. Diagnostic retry events must remain distinguishable
from the 48 scheduled generation attempts and cannot enter the primary collection
without an explicit versioned amendment.

Keep immutable original audio and record any derived conversion separately with
its own hash/settings and parent link. Audio/hash mismatch is an integrity error.
Descriptor/role inference failure is a per-field outcome and never a new generation
attempt. Existing successful fields survive another field's failure. Unknown or
semantically unsuitable but technically usable audio remains in the collection.

## Separate evidence records

| Record | Contents and authority |
| --- | --- |
| Intent | Requested role, tempo, timbre, duration, prompt and seed; never ground truth |
| Measurements | Existing Descriptors names/units/preprocessing and per-field failure; estimated BPM separate from annotations |
| Predictions | Four CLAP cosine scores, nullable decision, unconditional abstention, provenance and null validation receipts |
| Independent annotation | Audio-only observations, annotator/method, uncertainty, time and review history; separate from predictions |
| Final field label | Value/null, source, state, evidence, policy, eligibility and superseded-record links |

Preserve bass/drums/keys/lead as the only compatible scalar Role values. Role
annotations may also express multiple functions, ambiguous, out-of-taxonomy or
unknown in separate annotation-state fields; these never become new Query Role
values. A scalar role is null unless a reviewed observation supports exactly one.
Instrument/timbre descriptions remain diagnostic. Key uses existing exact normalized
syntax preserving spelling; no key estimator is adopted. BPM is positive finite,
LFER lies in [0,1], centroid is nonnegative Hz and RMS is nonnegative linear mean
with no arbitrary upper bound. Chroma alone is not key evidence.

Maintain independent per-field states: measurement, experimental prediction,
independently annotated, unresolved or failed, with source/evidence references.
Requested values cannot fill missing labels. An annotated BPM may later take
precedence over an estimate under existing behavior, without overwriting either.
Current production contracts and retrieval defaults remain unchanged.

## Grouping and fixed-policy assessment

A specification family is role intent × requested tempo × timbre condition: 24
families with two seed variants each. Both seeds and all derivatives belong to
the same family. Byte duplicates across families must be joined into one connected
analysis group before uncertainty estimation; preserve both identities and report
duplicate groups. No perceptual-duplicate equivalence is asserted.

Assess the fixed `clap-musical-function-abstain-v1` candidate on the entire
technically usable inventory. There is no training, development/confirmation split
or threshold fitting in v1. Treat this as a descriptive fixed-policy pilot. If
training, calibration, prompt selection or model selection is later requested,
create grouped development/confirmation ownership in a versioned amendment before
using labels for selection; the whole v1 inventory is already exposed assessment
data and cannot retroactively become untouched confirmation evidence.

## Independent audio labeling and review

Resource state: **unconfirmed**, explicitly reported by the user. TODO before final
protocol freeze: named annotation method, listener availability/competence, number
of independent ratings, review/adjudication responsibility and time/access budget.
No annotations or agreements are presumed to exist. Lack of resources does not
justify using predictions or generation intent as reference truth.

Proposed sampling is a census of every technically usable output, regardless of
intent, scores, abstention, descriptor failure or semantic disposition. Thus each
usable item has inclusion probability 1. Retain technical failures in the attempt
ledger and attrition denominators; they have no audio annotation. If resources
cannot support a census, amend/freeze a stratified probability sample and its
weights before annotation, rather than selecting high-scoring outputs.

TASK-035 prepares randomized opaque audio IDs and an analysis-only mapping bound
to audio hashes. Hide prompts, requested attributes, seeds, file names, model
identity, scores, provisional labels and other raters' responses. Present actual
audio with role-function definitions. Record each original response and permit
multiple roles, ambiguous/unknown/out-of-taxonomy, uncertain tempo and unknown key.
TASK-037 obtains labels. Review must retain disagreements and originals; absent
an agreed resolution, retain the disputed field as unresolved. A single listener,
if that is the available method, supplies a single-listener observation, never
inter-rater agreement or consensus. Resource-specific review rules remain TODO.

## Predeclared metrics and proposed support rules

Keep requested-intent fulfillment separate from role-score discrimination. Use
independent observations as references, not requested strata or classifier outputs.
Report denominators explicitly, including every scheduled attempt and field failure.

- Technical yield: usable outputs / 48; counts by requested condition and failure
  stage. Duration distribution/deviations are descriptive measurements.
- Coverage: known independent labels / usable audio, successful scores / usable
  audio, and non-null role decisions / usable audio, plus validation coverage per
  field. Unknown or disputed references remain outside known-label denominators
  and inside coverage/attrition tables.
- Role scores: per-role one-versus-rest AP where independently supported positive
  and negative role observations exist. Multiple-role references may enter that
  analysis only when each role's presence/absence was explicitly annotated; an
  unselected or unknown role is not automatically a negative. Publish support and
  tied-score handling. Proposed AP convention: group equal-score thresholds and
  sum precision × recall increments; no interpolated/trapezoidal substitute.
- Decisions: per-role precision/recall, confusion with an explicit abstention
  column, and abstention fraction on single-role known references. Abstentions
  count as missed decisions for recall; precision is undefined with zero decisions.
  The current always-abstaining policy has no role decisions and cannot pass a
  production-label gate. Do not substitute argmax to manufacture decisions.
- Tempo: absolute and relative error only where independent positive finite BPM
  exists; report reference counts, missingness and any explicitly annotated
  half/double ambiguity separately. No silent half/double correction. Key: no
  estimator accuracy result; report independent key coverage and unsupported output.
  Acoustic descriptors remain numerical measurements without perceptual-validity
  claims. No accuracy targets for those measurements are invented.

Proposed numerical reporting support: report role AP as an exploratory estimate
only with at least 5 known positives, 5 known negatives and 3 independent analysis
groups supporting each side. Otherwise report `insufficient_support` and raw
counts/scores. Conditional decision precision requires at least one decision and
is descriptive; any quality/promotion acceptance threshold is **none in v1**.
This is a reporting floor, not evidence of statistical power or validated accuracy.

Proposed uncertainty: 2,000 bootstrap replicates of whole connected analysis groups,
seed 20261109, percentile 95% intervals. Resample groups with replacement and retain
all their members, respecting multiplicity. Recompute metrics on each replicate;
report undefined replicate counts. Suppress the interval if fewer than 1,800
replicates have the required reference classes or the original support floor is
not met. Report insufficient support rather than deleting unsuccessful replicates
without disclosure. Counts and point estimates remain conditional on label coverage.
These analysis conventions require confirmation with the final protocol.

## Release inventories and reproducibility

TASK-034 exports versioned, checksummed inventories for all 48 attempts, immutable
audio/derived outputs, source/group mappings, descriptors and their failures,
experimental predictions, independent annotations, review events, final labels,
per-field eligibility/coverage, protocol/plan hashes and environment/command receipts.
No private rater information or large audio belongs in Git. Record distribution
restrictions from the selected generator/license before any audio publication.

Local protocol verification (no generation, inference or labeling):

```sh
uv run python scripts/validate_generated_plan.py
# Prints the plan hash, attempt count, per-role counts and family count.
git diff --check
```

Later commands are TODO in TASK-029/030/031/035/037/034; these implementations do
not exist yet. Do not present imagined generation/annotation commands as executable.
Final freeze must pin both the protocol and plan SHA-256 before generation.

## Open freeze gates

1. Confirm proposed 80/110/140 BPM, timbre descriptions, seeds and 10-second duration.
2. Confirm independent annotation resources and resource-specific review method.
3. Accept or revise reporting support/uncertainty conventions before assessment.
4. TASK-030 pins a compatible generator/license/runtime before production execution;
   incompatible controls require protocol amendment, not silent substitution.

TASK-028 remains in progress. This proposal permits review and downstream contract
planning but is not evidence of generated audio, acquired labels or validation.
