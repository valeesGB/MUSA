# Classifier presence feasibility v2 and v1 reassessment

## State

Recorded inference audit and exploratory diagnostics; separate predeclared
presence validation. Generated-domain suitability remains **not yet validated**.
The original v1 artifacts are immutable; v1 held-out data is already inspected.

## Updated

2026-11-08.

## Related records

[TASK-027](../tasks/TASK-027-classifier-feasibility.md),
[RM-003](../roadmaps/RM-003-synthetic-audio-benchmark.md),
[v1 experiment](2026-11-07-classifier-feasibility.md),
[OpenMIC specification](../datasets/openmic-presence-feasibility.md),
[OpenMIC source](../literature/openmic-2018.md),
[v2 protocol](../../benchmarks/classifier-feasibility-v2/protocol.json),
[v2 artifacts](../../benchmarks/classifier-feasibility-v2/README.md).

## Question and reproducibility context

User requested reassessment of issue #57/PR #68 on `issue-57-classifier-feasibility`.
Initial live readback: issue and PR open, PR unmerged, head `e38bdde`, base main.
GitHub connector returned 404; authenticated `gh` readback succeeded. No branch
replacement, merge, generation/retrieval pilot or manuscript edits.

V1's required full six-target coverage could never pass on IRMAS, independently
of classifier quality. Its no-go is a decision against adoption from available
evidence, not evidence of general incapability. Presence is now assessed
separately per class; exclusivity is untested. V1 predominant-label comparisons
remain annotation-agreement diagnostics, never verified absence comparisons.

V2 protocol committed at `e361c32` before new inference; grouped reference manifests,
audit and implementation committed at `c605666` before OpenMIC inference.
Development thresholds committed before each model's held-out pass: PANNs
`d99aea8`; Essentia `0d967dc`.
Use the existing `.venv-screening`, Python 3.12 and
[screening lock](../../requirements/screening.lock). Same pinned weights as v1;
verify bytes before model deserialization. CPU, four threads, no retraining.
The two model development passes overlap; timings are descriptive, not a controlled
throughput comparison. Audio/weights/archive/logs remain ignored under `data/`.

## Predeclared method

The protocol owns exact selection, mapping, aggregation, threshold fitting and
acceptance. OpenMIC supplies partial independent crowd presence/absence judgments
for five original targets, with strings-section references absent. All 502 selected
clips are 10 seconds: development 252 artists; held-out 250 different artists.
Selection is score-blind; at most one clip per artist; verify disjoint track, artist,
ID and byte identities. Every covered target has >=30 explicit positives and >=30
explicit negatives per split; preserve ambiguous/missing annotations as unknown.
Archive MD5 and selected member MD5 checks pass; these establish integrity only.

Fit maximum-development-F1 thresholds over all observed known development scores
plus 0 and 1; higher-threshold ties. This includes arbitrarily small observed scores.
No threshold is fitted for classes without positive and negative development support.
Report known-label coverage, prediction coverage, failures, TP/FP/FN/TN, precision,
recall, F1, tie-aware AUROC and step-integrated average precision (AP). Wilson 95%
intervals accompany precision and recall. Ranking excludes failed scores with
explicit scored denominators; failures remain in positive recall denominators.

Per-model/class reference-domain criterion: adequate support in both splits,
>=20 held-out positive predictions, no inference failures, audited inference,
precision Wilson lower >=0.80, recall Wilson lower >=0.60, AP >=0.80. These are
nominal class-specific intervals, not simultaneous guarantees. Precision depends on
this stratified sample's prevalence. A passing result would remain conditional on
vocabulary mapping and reference domain, never authorize a generated-audio screen.

## Commands

From repository root; protocol and manifests must be frozen before inference:

```sh
mkdir -p data/raw/openmic-2018
curl -L --fail --retry 3 --max-time 600 -o data/raw/openmic-2018/openmic-2018-v1.0.0.tgz \
  https://zenodo.org/records/1432913/files/openmic-2018-v1.0.0.tgz
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_presence.py prepare
uv run --python .venv-screening/bin/python --no-project python scripts/audit_instrument_inference.py panns
uv run --python .venv-screening/bin/python --no-project python scripts/audit_instrument_inference.py essentia
uv run --no-sync python scripts/validate_instrument_presence.py exploratory
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_presence.py infer --model panns --split development
# Commit the saved development ledger and thresholds before running heldout.
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_presence.py infer --model panns --split heldout
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_presence.py infer --model essentia --split development
# Commit the saved development ledger and thresholds before running heldout.
uv run --python .venv-screening/bin/python --no-project python scripts/validate_instrument_presence.py infer --model essentia --split heldout
uv run --no-sync python scripts/validate_instrument_presence.py summarize
uv run --no-sync python scripts/report_instrument_presence.py
uv run --python .venv-screening/bin/python --no-project python scripts/record_instrument_presence_run.py
sha256sum --check benchmarks/classifier-feasibility-v2/v1.sha256
uv run --no-sync pytest tests -q
```

Inference refuses to overwrite a saved v2 ledger. Reproduce inference in a separate
checkout/version and preserve published evidence. Offline summarize/report replay
needs no audio, model environment or network. The preparation parser was corrected
for directory/checksum-CSV archive entries before manifests or new inference; no
selection or annotation rule changed. Original download and model commands remain
in the v1 experiment. No missing quota was silently replaced.

## Audit and bounded diagnostic observations

Nine original clips per model, selected before diagnostics: first three development
piano, first three held-out piano, first three development organ, in manifest order.
All complete original vectors replay exactly (max absolute difference 0).

PANNs: native 527-label order matches sequential AudioSet CSV indexes and runtime
labels; strict Cnn14 state loading succeeds; evaluation mode active. Wrapper versus
direct forward calls and librosa versus soundfile/channel-mean/soxr loading each
have maximum difference 0 across all nine clips. No extra waveform normalization.
Cnn14's temporal max-plus-mean pooling means duration can affect scores. These checks
share upstream architecture/libraries; they are not independent golden predictions.

Essentia: pinned metadata confirms 1280-dimensional embedding node and 40-class
sigmoid head. Explicit 64-batch, 128-frame, hop-62, `same` final batch and `repeat`
last patch match defaults exactly. Nine source clips return 2–20 embeddings and
matching head rows; patch-mean replay is exact. Installed source identity is
`v2.1_beta5-1389-g36ec3d92`. Source inspection shows waveform zero-padding to complete
fixed batches and removal of padding outputs; calling all boundary behavior
“repeat padding” is incomplete. Native “No network created” warnings persist;
loaded-graph, replay and shape evidence find no discrepancy, but the warning's
precise cause and an independent golden graph-output comparison remain unresolved.

All 69 saved variant vectors succeed (PANNs 30; Essentia 39). Three-second crops
have **no inherited presence truth**; record scores only. First/center/last PANNs
piano scores for the three held-out examples span 0.0014–0.0467, versus original
whole-clip scores 0.0010–0.0298. Shortening those recordings does not recover their
development-scale piano confidence. On three development piano clips, repeat to
10 seconds yields 0.366–0.579 versus native 0.454–0.550; zero padding yields
0.182–0.242. Zero padding/repetition are not neutral duration controls. Essentia's
patch discard/repeat and padding scores are also saved. This bounded probe shows
sensitivity, not the causal effect of duration independently of content; mixture,
timbre, recording domain and annotation density remain confounded. No mixture
isolation experiment or human crop adjudication was performed.

## Exploratory saved-score reassessment of v1

These calculations are explicitly **not a new validation run**. The v1 artifacts
and original thresholds/negative results remain unchanged.

- Essentia piano: original threshold 0.80 exceeds all held-out positives
  (max 0.7780); held-out positive median 0.6019, other-annotation median 0.147
  (rounded prior inspection). Exploratory held-out annotation AUROC 0.859.
  Expanded development-only search still picks 0.8753 and held-out recall stays 0:
  finer threshold search alone does not fix transfer. Separation warrants study,
  not selecting a replacement threshold on inspected held-out data.
- Essentia organ: all five development positive scores 0.0072–0.0146 were below
  the v1 grid minimum 0.05. Every grid F1 tied at zero, selecting 0.90. Expanded
  development-only candidates select 0.01383, giving development recall 2/5 and
  exploratory held-out recall 1/5. Threshold search was inadequate; performance
  remains limited and annotation negatives remain unverified.
- PANNs piano: development positive median 0.4540 versus held-out 0.01591;
  expanded development threshold 0.4373 still has held-out recall 0. Exploratory
  held-out annotation AUROC 0.791. Preprocessing/replay checks above show no
  discrepancy; crop diagnostics do not establish the remaining cause.

## Independent presence results and limits

Both models complete 502/502 references with zero failures (1,004 new native
vectors). All audit checks pass at the predeclared tolerance; see the limitations
above on what this establishes. [Per-class report](../../benchmarks/classifier-feasibility-v2/metrics.md)
and [full summary](../../benchmarks/classifier-feasibility-v2/summary.json) retain
all classes, exact thresholds, split support, uncertainty, unknown prediction
counts and denominators.

**No model/target meets the complete reference-domain acceptance gate.** For both
models, piano, guitar, bass, drums and synthesizer are `criterion not met` at the
predeclared operating points. Strings is `insufficient evidence`, without fitted
thresholds. No generated-domain target is eligible. Every covered target misses
the precision Wilson lower-bound requirement; some also miss other criteria.
This preserves an adoption restriction without a blanket classifier-capability verdict.

| Model/target | Held-out P / R | Precision 95% interval | AP / AUROC |
| --- | --- | --- | --- |
| Essentia piano | 0.875 / 0.933 | [0.719, 0.950] | 0.970 / 0.955 |
| Essentia guitar | 0.923 / 0.727 | [0.759, 0.979] | 0.951 / 0.953 |
| PANNs piano | 0.906 / 0.967 | [0.758, 0.968] | 0.973 / 0.976 |
| PANNs guitar | 0.933 / 0.848 | [0.787, 0.982] | 0.987 / 0.986 |

Ranking evidence for piano/guitar is promising in this selected reference domain.
The conservative gate remains unmet; do not relax it after seeing outcomes.
PANNs development thresholds for piano, bass, drums and synthesizer are below
0.05, confirming the need to include small-score candidates. Known-label coverage
on held-out references ranges from 60/250 to 64/250 (24.0–25.6%); strings is 0/250.
Conditional metrics do not label the remaining unknown clip/class pairs.

PANNs piano positive medians are 0.339 development and 0.432 held-out, unlike the
v1 collapse. Essentia piano medians are 0.769 and 0.847. Same-duration v2 references
show useful transfer, but differences in audio population, mixture/context and
annotation semantics prevent attribution to one cause. No high-performing class
is silently substituted into the original target matrix.

Descriptive CPU clip totals/medians: Essentia development 272.522/1.048 s,
held-out 237.040/0.942 s; PANNs development 57.204/0.227 s,
held-out 57.513/0.231 s. Decode/resampling included, initialization/serialization
excluded; development passes overlap. No controlled throughput comparison.

Verification: 204 tests pass with two existing warnings; deterministic offline
summary/report replay, v1 checksum preservation, model checksums, changed/new
Markdown targets and `git diff --check` pass. [Run receipt](../../benchmarks/classifier-feasibility-v2/run.json)
records environment, source/artifact/log hashes and threshold-freeze commits.
PR #68 remains open and unmerged; issue #57 stays open pending merge.

Strings remains insufficient evidence, with no positive or negative references.
OpenMIC is naturally occurring polyphonic music, not generator output; target
subtype mismatches, crowd-confidence uncertainty, small selected support,
prevalence selection and unresolved pretrained-training overlap limit inference.
A missed acceptance criterion applies to the predeclared F1-selected operating
point, not every possible threshold or implementation. Alternative policies require
new development and untouched confirmation; do not retune on these held-out scores.
No classifier-generated agreement or prompt labels are used as ground truth.
No generated audio was tested in v1 or v2. Independent generated-domain labels
and strings-section coverage remain required before downstream adoption; do not
start TASK-032 or the full generation/retrieval pilot from this assessment.
