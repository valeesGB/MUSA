# Benchmark-aligned classifier redesign v2

## State

Architecture and contract design requested 2026-11-08; TASK-036 now implements
the experimental CLAP candidate described below. No trained replacement or
validated decision policy is adopted. This supersedes instrument-family
score sums as the intended RM-003 role-classification design, not their historical
API or evidence. The 2026-11-09 user correction removes validation on other
benchmarks: TASK-036 owns interface/implementation readiness, while TASK-037 owns
later labeling/validation against generated sounds. TASK-036 is the default M1
(former M1b); historical TASK-027 is not a prerequisite. Existing compatible contract fields
and semantics are retained; software checks do not establish classifier accuracy.

## Updated

2026-11-09.

## Related records

[RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[TASK-036](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-036-benchmark-classifier-redesign.md),
[TASK-037](https://github.com/valeesGB/MUSA/blob/main/docs/tasks/TASK-037-generated-classifier-validation.md),
[Query and metadata contracts](retrieval-contracts-v1.md),
[implemented models](../../src/musa/retrieval/contracts/models.py),
[benchmark v1](../../benchmarks/v1/protocol.md),
[legacy score sums](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/design/classifier-role-score-sums.md),
[FSLD reference semantics](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/datasets/fsld-role-validation.md),
[failed role assessment](https://github.com/valeesGB/MUSA/blob/issue-57-classifier-feasibility/docs/experiments/2026-11-08-fsld-role-score-validation.md).

## Targets come from the benchmark

The redesigned analysis layer must supply field-addressable evidence matching
MUSA's existing requests. It must not treat every field as an instrument label
or add new structured Query values to accommodate a model vocabulary.

| Contract field | Planned producer | Output semantics / restriction |
| --- | --- | --- |
| `role` | Candidate musical-function producer; learned head optional later | Exactly bass/drums/keys/lead score keys, with a nullable decision. Source bass/percussion/chords/melody map to these roles; piano/guitar/strings/synth remain instrument tags. |
| `bpm` | Existing MUSA tempo estimator, separate from annotated BPM | Positive finite BPM estimate or null/failure; do not put estimates in the annotated catalog slot. Preserve annotated-before-estimated execution behavior. |
| `key` | Separate optional key estimator, if later validated | Normalize using the existing exact Key syntax and preserve spelling. Currently unsupported: null with reason. Chroma alone is not a key prediction. |
| `lfer` | Existing MUSA descriptor | Ratio in [0,1], or null/failure. |
| `spectral_centroid_hz` | Existing MUSA descriptor | Nonnegative finite Hz, or null/failure. |
| `rms_mean` | Existing MUSA descriptor | Nonnegative finite linear RMS, or null/failure; no arbitrary upper bound. |
| `text` | Existing CLAP retrieval path and separately sourced catalog text | Not a classifier target or semantic ground truth. Instrument outputs remain diagnostic unless a separately frozen validated metadata policy allows them. |

`vocal`, `fx` and `other` are not Query Role values. Preserve native outputs for
such content separately; do not coerce it into one of the four target roles or
add these as new retrieval filters. Mixed/out-of-taxonomy audio needs abstention
assessment. A scalar four-class argmax is not an adequate rejection policy.

## Model architecture proposal

Keep the four-role interface and separate instrument diagnostics. Candidate model
selection, an optional learned head and score/decision policy remain proposals;
there is no new training or validation campaign on FSLD, OpenMIC, IRMAS or another
benchmark in this plan. Prior artifacts remain historical evidence, not a new
readiness gate. A supervised four-role head is one possible later redesign if
independently labeled generated development data support it; it is not required
before generation or contract integration.

Instrument identity does not determine bass, percussion, chordal accompaniment
or melody. Do not fill roles from prompts, native instrument argmax or failed
family-sum thresholds. Preserve complete native scores and identify unsupported
role inference explicitly. Sharing a representation with CLAP retrieval, if later
chosen, must be disclosed when interpreting evaluator independence.

Keep independent per-role scores where available, scalar nullable decisions and
abstention for ambiguity. Scores use declared semantics and are not assumed
calibrated probabilities; legacy raw sums may exceed one in their own diagnostic
record. Multi-positive results stay in diagnostics, never in scalar Membership.role.
Freeze any initial candidate policy as experimental. Fit or revise thresholds,
calibration or a learned head only on a designated generated development subset;
reserve generated confirmation groups for later TASK-037 assessment.

## Proposed prediction envelope

This is an analysis-side record, not a replacement Query, Response or Membership.
TASK-036 implements strict typed schemas/fixtures; version finalization belongs
to the classifier protocol. Proposed fields:

- `schema_version`: `musa-benchmark-prediction-2.0.0`.
- `sample_id`, `audio_sha256`: bind to the authoritative sample inventory; retain
  real FSLD IDs today. Future synthetic identities must use TASK-029's versioned
  source contract, never fabricated `fsld:` identifiers.
- `producer`: model/checkpoint/encoder/preprocessing/code/configuration hashes,
  label order, dataset/split manifest references, decision-policy hash and runtime.
- `role`: all four named nullable `scores`; `score_semantics`; `decision` (Role or
  null); `status` (`predicted`, `abstained`, `unsupported`, `failed`); `reason`;
  nullable reference-domain and generated-domain validation receipt references.
  Preserve these fields; no new external-reference receipt is required. Before
  TASK-037, the generated-domain receipt is null and the output is unvalidated.
- `descriptors`: existing Descriptors record or referenced validated artifact;
  reuse Measurement provenance and per-field failure semantics, including BPM.
- `key_estimate`: exact normalized key or null, status/reason and producer/evidence
  references; separate from annotated catalog key. Unsupported until validated.
- `native_diagnostics`: instrument vectors, vocabulary/mapping identity, legacy
  sums and errors kept separate from the four-role head.

All four role keys are mandatory, matched by name, not positional guesswork.
Successful inference has finite scores for each role under declared semantics;
failed/unsupported head inference has four null scores and no decision. An
abstention after successful inference retains its scores. `predicted` means an inference output under a
frozen policy, not validated accuracy; it requires a single valid Role and policy
provenance. Validation receipts may be null. Promotion is gated separately; all other statuses require
null decision and nonblank reason. Never represent failure as four zero scores.
Reject unknown fields, nonfinite/boolean scores, duplicate IDs, hash disagreement,
unknown policies and partial/changed vocabularies. Retain native diagnostics even
when the new head fails. Export JSON records and ordered provenance manifests
consistent with current artifact validation conventions.

## Contract boundary and data flow

Audio/inventory → role head plus descriptor extraction → prediction ledger →
explicit eligibility/promotion adapter → optional catalog metadata.
Independent evaluation labels follow a separate path and never come from the
prediction ledger used by filtering.

Current Query/Response schemas remain unchanged. Classifier inference is offline
and prompt-blind; the model does not receive the query or generation request.
The catalog adapter, when adopted, may promote a non-null role decision only with
an applicable validation receipt and policy. A prediction is model-derived
provenance, never a human `annotation_mapping` or `fsld-conservative-1` label.
Preserve existing source annotations rather than overwriting them; compare model
metadata in a separate catalog/artifact version. Independent annotation-based
metrics must not count promoted predictions as reference truth.

Current Membership.role is non-null. Pending TASK-029's nullable/source-aware
contract, abstentions stay only in the sidecar ledger; an adapter must reject
promotion rather than invent a role. Role-unknown candidates must not be silently
removed from the benchmark inventory. No sentinel strings or fake FSLD identities
are an ingestion workaround.

BPM estimates remain `Descriptors.estimated_bpm`, not `Membership.bpm`; current
benchmark C has no estimator fallback, while B/D/D-no-BM25 do. Acoustic outputs
retain their current names/units. Estimated key has no current production fallback:
retain it in the sidecar until a separately versioned policy allows use. BM25
continues indexing only independently supplied text_tags. No role scores, prompts,
filenames or evaluation labels are silently appended to text.

## Implementation checks now, generated-sound validation later

TASK-036 checks schemas, field names/units, producer/checkpoint/policy identities,
finite scores, nullable decisions, abstention/failure behavior, cache invalidation,
replay and native-output preservation. Fixtures and bounded inference smoke check
software behavior only. No classifier accuracy test on another benchmark is a
prerequisite for TASK-028, generation or pipeline integration.

TASK-028 predeclares the generated-sample labeling and validation protocol and records its
unresolved parameters. TASK-030/032 produce and inventory the fixed attempts;
TASK-035 prepares blinded annotation materials; TASK-037 then obtains independent audio-based annotations, assesses classifiers
and sample properties, and exports final per-field labels for TASK-034 release.
Retrieval comparisons and production engine integration are outside this roadmap.
Generation requests and classifier agreement remain separate from reference labels.

The later protocol must define:

1. Generated audio inventory/hashes, role/condition strata and annotation method,
   with explicit ambiguous/multiple/unknown/negative semantics. Sample across all
   screen dispositions rather than selecting classifier-approved examples.
2. Grouped generated development and confirmation subsets, keeping specification
   families, seeds/derived variants and byte duplicates together. Freeze groups
   before classifier-driven selection or tuning. If no fitting occurs, declare a
   fully fixed-policy assessment instead of inventing a training requirement.
3. Any model/head/threshold/calibration selection on generated development only;
   commit final policy/checkpoint before confirmation scoring. Never tune on the
   final generated confirmation labels or use prompts as training truth.
4. Per-role P/R/AP and confusion where defined, abstention, known-label/prediction
   coverage, group-aware uncertainty, support counts and all inference failures.
   Numeric support/pass criteria and sample sizes are TODO before validation.
   Include short/long clips and mixed/out-of-taxonomy cases when labeled support
   exists; unsupported claims stay explicit.
5. Independent evaluation labels separate from predicted catalog metadata. If a
   classifier supplies retrieval filters, its own outputs cannot also establish
   correctness. Receipt/promotion decisions are class/domain/policy-specific.

TASK-037 records measured evidence, limitations or insufficient support. Before
that assessment, outputs may be saved and inspected as experimental predictions,
but no validated role accuracy or automatic production-label adoption is implied.
Historical protocols/results remain immutable; no additional external-benchmark
validation or fresh external reference acquisition is planned.

## Open questions

- TASK-036 implements the fixed CLAP musical-function candidate with unconditional
  abstention; candidate quality and decision-policy adoption remain TASK-037.
- TODO in TASK-029: source-aware synthetic identity and nullable catalog metadata.
- TODO in TASK-028/037: generated validation budget, label resources/method, groups,
  metrics and numeric acceptance rules. Their absence does not block generation
  planning, but prevents later classifier-quality claims.
- Key model adoption remains deferred; current contract-aligned output is
  explicitly unsupported rather than an invented prediction.

## Change history

- 2026-11-09: User removes external-benchmark validation and moves classifier
  assessment after generated sounds exist. Retain compatible fields and replace
  the former fresh-reference prerequisite with software readiness checks.

- 2026-11-09: RM-003 refocused on generation, labeling and validation; default M1
  is TASK-036 software readiness and TASK-034 releases the labeled dataset.

## Implemented experimental candidate — 2026-11-09

TASK-036 implements [musa.screening](../../src/musa/screening/) and
[batch CLI](../../scripts/predict_musical_roles.py). The strict v2 prediction
record retains validated Descriptors, unsupported key, separate native diagnostics,
producer hashes/runtime and nullable validation receipts. CLAP has no native
instrument vector: its diagnostics are empty rather than fabricated. The schema
can preserve separately supplied instrument diagnostics even when role inference fails.

The frozen `clap-musical-function-abstain-v1` policy uses, in bass/drums/keys/lead order:

- “An audio loop providing the low-pitched bass foundation.”
- “An audio loop providing the rhythmic percussion part.”
- “An audio loop providing chordal harmonic accompaniment.”
- “An audio loop playing the main lead melody.”

Scores are float64 dot products of normalized frozen CLAP embeddings, declared
cosine similarities, never probabilities. All successful outputs abstain with null
decision and “Experimental scores; decision policy awaiting generated-data validation.”
Both validation receipts remain null. This shares CLAP's representation with retrieval;
it supplies no independent quality evidence. No query, request or annotation enters
inference; sample memberships select paths only. No production adapter is installed.

The batch CLI verifies existing sample/descriptor manifests and their input files;
`--sample-input-root` allows the audit inputs to live separately from descriptor
inputs. A descriptor artifact may cover an ordered subset of the sample inventory;
unknown IDs and hash disagreement are rejected. Optional `--sample-ids` selects an
explicit ordered subset. Descriptors join by identity, never position. Their failures
remain independent of role inference. Annotated-first BPM behavior is unchanged.

One writer per cache/output directory is supported. Successful numerical cache
entries bind verified audio bytes to the complete producer configuration, including
policy/descriptions/mapping, encoder/checkpoint/tokenizer, code and execution device.
Identity and descriptors stay outside the cache. Invalid cache receipts/schema are
recomputed; inference failures retry. Atomic content-addressed records followed by
an atomic manifest commit preserve a completed ledger across interruption.
`load_predictions` verifies checksums, ordered identities and producer consistency.
Missing/invalid audio receives a per-sample failure; inventory hash disagreement
fails preflight. Unknown policies are rejected before sample inference.

[Software evidence](../experiments/2026-11-09-screening-interface.md) completes
implementation readiness only. TASK-031 owns pipeline integration, TASK-029 owns
synthetic identities and TASK-037 owns generated-audio quality/policy validation.
