# Automatic benchmark v1.0.0

State: frozen protocol, 2026-11-05; no retrieval results. TASK-010.

## Inputs and split use

Fourteen development and fourteen evaluation requests, two per category, are
manually specified without inspecting retrieval outcomes. English is declared,
not language-detected. Use development only for debugging/tuning; never choose
thresholds or model settings on evaluation outputs. Equal category counts make
small coverage checks practical; these are diagnostic requests, not a representative
sample of producer demand. Acoustic thresholds are fixed numeric probes, not
validated mappings from adjectives. Impossible requests deliberately use 1e9/2e9
BPM or Hz; verify zero matching candidates on each actual library before treating
them as expected-empty controls. If not zero, report invalid control, do not
silently replace it. No sample-level train/test split: this is retrieval over a
fixed library. Canonical sound IDs preserve byte duplicates; report duplicate
counts from audit and do not infer independence of results.

Before final runs execute scripts/validate_benchmark.py; preserve freeze.json,
Git revision/dirty diff, all input manifests and result files. The hash covers
both splits, configurations and this protocol. Any change requires a new version
and lock, with reason and development evidence, before rerunning all comparisons.
No final evaluation has been run for this freeze.

## Executable ablations

configurations.json and musa.evaluation.benchmark project_query/rank_candidates
specify execution. Apply only projected constraints before ranking; rank the
ENTIRE eligible candidate universe, then truncate at original top_k=5. No branch
candidate cutoff. A uses normalized CLAP cosine, no constraints. B uses all six
constraints, no text encoding, canonical ID ascending. C uses role, annotated BPM
and exact corrected catalog key, dense plus BM25 equal-weight RRF constant 60.
C must not receive descriptors: missing annotated BPM is excluded if constrained,
without estimated fallback. D uses all constraints and the same RRF; D-no-BM25
uses all constraints and dense cosine. B/D use annotated BPM before estimated.
No acoustic key estimation; keys always use corrected catalog labels. Filters
use adopted Query v1 semantics (4% default, opt-in half/double, inclusive bounds,
strict missing exclusion, exact key spelling). Full descriptor preprocessing and
CLAP remain adopted TASK-004/005 versions. BM25 text/index/tokenization are owned
by TASK-008: final runs must record its frozen artifact/configuration hash and
use it identically for C/D; changing it after evaluation requires a new benchmark
version. Zero BM25 scores remain ranked with ID ties, including no lexical hits.
RRF uses 1/(60+one-based rank) in each branch. All score ties use ID ascending.
No-text execution uses ID ascending for every configuration, no encoder call.

Always retain original request, projected execution query, ignored constraint
names, configuration and engine Response. Response.query is the execution query;
metrics use ORIGINAL requests, including constraints a baseline ignores. Unsupported
constraints are deliberate ablations, not missing failures or silently relaxed
production filters. Comparison bundles must have one outcome per request/config.
All use the same catalog membership and audited sample identity. Missing required
embedding/descriptor rows remain failures accounted against the original library;
never shrink denominators invisibly. Report indexable and field-success fractions.

## Metrics and denominators

Compute k=1,3,5 prefixes of the fixed top-5 response. For each original requested
field, independently recompute pass/fail/missing against declared artifact values,
not engine diagnostics. Filter compliance uses the execution source policy for
that configuration; unsupported original fields are still evaluated using the
D source policy. Missing, failed, nonfinite and absent slots are not passes.
Requested-slot compliance = passes/(k * number of requests with that field),
including failed queries and expected-empty controls. Also report returned-item
compliance = passes/returned slots for those requests, null if zero; report missing
and failed-value counts separately. Joint compliance requires every original
constraint to pass. Semantic-only requests have no compliance denominator.
Per-query slot scores are passes/k; macro means equally weight requests, and
category macro means equally weight nonempty categories. Publish denominators
and per-query records; never average undefined values as zero.

Annotation agreement is a separate descriptive check, not independent validity.
Only fsld-conservative-1 eligibility true for the specific catalog membership/field
qualifies; false/null/inferred/fallback labels are unknown, not disagreements.
Role annotation P@k lower bound = eligible matching slots/(k * role requests).
Conditional agreement = eligible matches/eligible returned labels (null at zero).
Eligibility coverage = eligible returned labels/(k * role requests). For BPM/key
use the same three quantities on their requested-field subsets, comparing only
eligible human annotations (no estimated BPM). Report eligible single-annotator
and multi-annotator counts separately. Return missing slots and failure outcomes
in fixed denominators; unknown labels do not enter conditional agreement. These
checks reuse source annotations used by filters and are not independent tests of
musical correctness. No semantic Recall, stylistic MRR/NDCG or perceived relevance.

Result-slot coverage = sum returned/(k * all requests); query coverage = nonempty
successful outcomes/all requests. Empty rate = successful zero-result outcomes/all
requests; failure rate = failed outcomes/all requests. Failure is exception,
invalid response, unknown/duplicate result ID, missing artifact or timeout (120 s
per stage); exclude its partial result and retain error. Empty is a valid response.
Report ordinary 12-request and impossible 2-request strata alongside pooled values
so correct abstention is visible. Expected-empty accuracy = successful empty
controls/validated impossible requests; null if controls not validated. Fewer-than-k
never causes padding with duplicate items. Report all numerators and denominators.

## Latency and reproducibility

Use perf_counter_ns wall time, CPU query inference, one worker, no concurrent
benchmark jobs. Synchronize any GPU before/after timed regions if a supplemental
GPU timing is reported separately. Capture OS/kernel, CPU model/core count, RAM,
Python/package lock, BLAS/thread settings, model/checkpoint/tokenizer hashes,
CPU/GPU devices, storage, catalog/artifact hashes, Git revision/dirty diff and
benchmark hash. Fix OMP/MKL/OPENBLAS threads to 1 before process start. No network
or downloads inside timing; all artifacts already local. No-text encoding is N/A,
not zero in encoding distributions; B encoding is N/A.

Cold: five fresh child processes per request/config. Record initialization/load,
first encoding, first retrieval separately; fresh process is process-cold, OS file
cache is uncontrolled and must be stated. Encoding includes tokenization and model
forward/normalization, excludes loading. Retrieval takes a precomputed vector and
includes filtering, scoring, fusion, top-k and response construction; excludes
encoding and artifact loading. Record separate total load+encoding+retrieval.
Warm: one loaded process, five untimed warmups per applicable request/config then
30 timed repetitions, in stable query-ID order for each of the five configurations.
Disable text-embedding memoization during timing; do not reuse result caches.
Do reuse loaded library/model. Preserve raw times/failures. Report per-query and
pooled median and nearest-rank p95 (sorted position ceil(.95*n)), sample counts,
failures and request category, separately cold/warm and stage. Exclude failed
samples from latency summaries but show their counts/rate; no successful samples
means null. Do not mix loading, encoding and retrieval or claim an end-to-end
median is the sum of stage medians. No predetermined latency/quality win required.

When A projection removes every constraint from a constraint-only request, its
execution payload is an internal baseline descriptor, not a valid user Query.
The benchmark adapter ranks the entire index by canonical ID without constructing
an engine Response; preserve raw IDs and the original request. Do not send this
empty projection to the production Query validator. The same rule applies to C
when the original request contains only acoustic constraints. Such internal
outcomes undergo the same ID/count validation and metric accounting.
