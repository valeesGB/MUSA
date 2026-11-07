# RM-002: Audio-language judges for retrieval evaluation

| Field | Value |
| --- | --- |
| ID | RM-002 |
| Status | active |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| Documentation PR | [#40](https://github.com/valeesGB/MUSA/pull/40) — open for review, unmerged |
| Supersedes | none |
| Replaced by | none |

## Goal and completion criteria

Evaluate whether audio-language judges can provide useful, reliable assessments
of MUSA's retrieved music loops, comparing local direct-audio, hosted direct-audio
and caption-based text judging. Judge quality is an empirical question; no
particular model, performance gain or agreement level is assumed.

- [ ] M1–M5 exit criteria have linked acceptance evidence.
- [ ] Frozen queries, blinded top-5 pools, rubrics, prompts, splits, model identities,
  judgments and run manifests support reproducible analysis with explicit failures.
- [ ] Reliability controls and retrieval comparisons are reported with coverage and uncertainty.
- [ ] Human/model agreement uses validated independent matched human observations;
  absent usable human data leave this criterion and the study completion pending.
- [ ] An evidence-linked final report and reproduction guide assess all criteria and limits.

## Scope and requirements

Confirmed by the planning request; [context](../context.md) owns scope:

- Register this roadmap, eight tasks, one tracker and five milestones now;
  keep RM-002 draft, tasks todo and all nine issues open. This step starts no evaluation implementation.
- Study local, hosted and caption-based judge approaches; survey before selecting models.
- Audit existing listening queries and prepare blinded top-5 retrieval pools.
- Specify rubrics, splits, controls, adapters, judgment records and run manifests;
  follow with resumable execution, pilot reliability, frozen study and reporting.
- Treat human-data availability as a prerequisite for human/model agreement claims.
  TASK-014 supplies software and top-1 trials, not established human judgments.
- Publish planning through a dedicated documentation PR without closing implementation issues.

Outside scope: retrieval-engine changes, encoder/ranker tuning on judged outcomes,
LLM query interpretation, reference-audio queries, composition, REAPER integration,
and a claim that model judgments constitute independent musical ground truth.
RM-001 retains its historical automatic-only first-deliverable scope; RM-002 is an
additional evaluation study and does not supersede it.

## Assumptions, proposed defaults, and open questions

These are proposals to resolve in TASK-015/016, not adopted experimental settings.

- Start from TASK-014's 25 English listening queries and A (unconstrained text),
  B (metadata-only, ID ordered) and D (strict hybrid) configurations. Audit the
  actual suite and regenerate top-5 pools: current trials contain top-1 per system.
- Use the verified full library and frozen retrieval artifacts as the starting
  point; preserve rank/system membership privately when candidates overlap.
- Propose anchored 1–5 semantic prompt fit, musical constraint fit and production
  usability ratings aligned with TASK-014, plus preference/tie/abstention outputs.
  Audio models need not be reliable for exact BPM/key; caption judges cannot hear
  details omitted by their captioner. Keep deterministic constraint checks separate.
- Propose pointwise judgments as reusable pooled labels and blinded pairwise
  comparisons for preferences/order controls; TASK-016 must fix presentation and aggregation.
- Propose disjoint development/pilot/final query sets with audio-byte duplicate
  groups audited across sets; disclose perceptual-duplicate and pretraining-contamination uncertainty.
- Propose within-query aggregation, rank-aware top-5 summaries and query-level
  uncertainty; choose exact agreement statistics and sample requirements before runs.
- Local resources may use the two RTX A6000 GPUs, subject to model feasibility.
  TODO: shortlist/model revisions, provider access, budget, audio preprocessing,
  rubric anchors, sample sizes/repetitions, split seed, thresholds and final metrics.
- TODO: actual completed human sessions and independently comparable rating units.
  Top-1 human observations support only matched top-1 comparisons; further top-5
  human collection needs a documented protocol and cannot be inferred from software tests.

## Milestones

| Order | Milestone | Work and deliverables | Exit criterion | Dependencies / tasks |
| --- | --- | --- | --- | --- |
| 1 | M1: Evidence and protocol | Verified survey, pilot shortlist, anchored rubrics and frozen split/control/analysis protocol. | Survey covers all three families; a versioned protocol resolves scoring, thresholds, splits, controls, analysis and human-data prerequisites before final runs. | [TASK-015](../tasks/TASK-015-judge-survey.md), [TASK-016](../tasks/TASK-016-judge-protocol.md) |
| 2 | M2: Evaluation inputs and contracts | Audited listening queries, blinded top-5 pools, human-overlap audit and versioned adapter/judgment/manifest contracts. | Reproducible pools preserve all ranks/empty slots with no judge-facing identity leakage; schema fixtures and manifests validate all three families. | [TASK-017](../tasks/TASK-017-judge-pools.md), [TASK-018](../tasks/TASK-018-judge-contracts.md) |
| 3 | M3: Judge execution | Local, hosted and caption-based adapters plus validated resumable execution. | Each family passes real bounded smoke checks; fault, interruption/resume and cache invalidation evidence meets the contract. | [TASK-019](../tasks/TASK-019-judge-adapters.md) |
| 4 | M4: Reliability and retrieval study | Pilot controls, frozen judge selection, final retrieval study and matched human/model analysis. | Pilot go criteria are met, final analysis is reproducible, and human comparison has validated matched observations with counts/uncertainty; absent human data keep completion pending. | [TASK-020](../tasks/TASK-020-judge-pilot.md), [TASK-021](../tasks/TASK-021-judge-study.md) |
| 5 | M5: Reporting and reproduction | End-to-end reproduction guide, artifact inventory and final evidence-linked report. | Guide reproduces analysis tables, every conclusion is traceable, all milestone criteria are assessed and material limitations are explicit. | [TASK-022](../tasks/TASK-022-judge-report.md) |

## Task and issue decomposition

All tasks are todo; dependency readiness permits future work but does not record
implementation progress. TASK-018 can follow TASK-016 alongside TASK-017;
TASK-019 needs TASK-018. TASK-020 joins prepared pools and working adapters.

| Task | Issue | Milestone | Depends on |
| --- | --- | --- | --- |
| [TASK-015](../tasks/TASK-015-judge-survey.md): Survey local, hosted, and caption-based judge approaches | [#32](https://github.com/valeesGB/MUSA/issues/32) | M1 | none |
| [TASK-016](../tasks/TASK-016-judge-protocol.md): Freeze scoring rubrics, splits, controls, and analysis protocol | [#33](https://github.com/valeesGB/MUSA/issues/33) | M1 | [TASK-015](../tasks/TASK-015-judge-survey.md) |
| [TASK-017](../tasks/TASK-017-judge-pools.md): Audit listening queries and prepare blinded top-5 pools | [#34](https://github.com/valeesGB/MUSA/issues/34) | M2 | [TASK-016](../tasks/TASK-016-judge-protocol.md), [TASK-014](../tasks/TASK-014-human-listening-interface.md) |
| [TASK-018](../tasks/TASK-018-judge-contracts.md): Define judge adapters, judgment records, and run manifests | [#35](https://github.com/valeesGB/MUSA/issues/35) | M2 | [TASK-016](../tasks/TASK-016-judge-protocol.md) |
| [TASK-019](../tasks/TASK-019-judge-adapters.md): Implement local, hosted, and caption-based adapters with resumable execution | [#36](https://github.com/valeesGB/MUSA/issues/36) | M3 | [TASK-018](../tasks/TASK-018-judge-contracts.md) |
| [TASK-020](../tasks/TASK-020-judge-pilot.md): Pilot shortlisted judges and run reliability controls | [#37](https://github.com/valeesGB/MUSA/issues/37) | M4 | [TASK-017](../tasks/TASK-017-judge-pools.md), [TASK-019](../tasks/TASK-019-judge-adapters.md) |
| [TASK-021](../tasks/TASK-021-judge-study.md): Run frozen evaluation and compare human/model judgments | [#38](https://github.com/valeesGB/MUSA/issues/38) | M4 | [TASK-020](../tasks/TASK-020-judge-pilot.md) |
| [TASK-022](../tasks/TASK-022-judge-report.md): Publish reproducibility guide and final evaluation report | [#39](https://github.com/valeesGB/MUSA/issues/39) | M5 | [TASK-021](../tasks/TASK-021-judge-study.md) |

## GitHub labels and milestones

Every issue uses `roadmap:rm-002`; the tracker also uses `epic` and
`area:evaluation`. Task labels reuse `area:evaluation`, `area:contracts`,
`area:data` and `documentation` according to deliverables. The tracker has no
milestone. All issues are open and unassigned; milestones have no due dates.

| GitHub milestone | Task issues |
| --- | --- |
| [RM-002 M1: Evidence and protocol](https://github.com/valeesGB/MUSA/milestone/6) | [#32](https://github.com/valeesGB/MUSA/issues/32), [#33](https://github.com/valeesGB/MUSA/issues/33) |
| [RM-002 M2: Evaluation inputs and contracts](https://github.com/valeesGB/MUSA/milestone/7) | [#34](https://github.com/valeesGB/MUSA/issues/34), [#35](https://github.com/valeesGB/MUSA/issues/35) |
| [RM-002 M3: Judge execution](https://github.com/valeesGB/MUSA/milestone/8) | [#36](https://github.com/valeesGB/MUSA/issues/36) |
| [RM-002 M4: Reliability and retrieval study](https://github.com/valeesGB/MUSA/milestone/9) | [#37](https://github.com/valeesGB/MUSA/issues/37), [#38](https://github.com/valeesGB/MUSA/issues/38) |
| [RM-002 M5: Reporting and reproduction](https://github.com/valeesGB/MUSA/milestone/10) | [#39](https://github.com/valeesGB/MUSA/issues/39) |

## Interfaces and behavior

Proposed interfaces to freeze in TASK-018:

- Inputs: versioned English query/constraints, opaque candidate ID, verified audio
  bytes/hash, rubric/prompt/protocol versions and adapter capabilities. Direct-audio
  judges receive audio; caption-based judges receive independently generated captions
  with captioner provenance. Neither receives catalog labels as perceptual evidence.
- Keep judge-facing payloads separate from canonical audio identity, system, rank,
  retrieval scores, tags and the unblinding map. Reconstruct original ranked lists
  after judging without leaking the generating configuration.
- Outputs: validated per-dimension scores, preference/tie/abstention, supported
  evidence/rationale, explicit unsupported/error states and raw-response references.
  Missing or invalid output is never converted into a valid score.
- Manifests bind query/pool/audio/caption hashes, model/checkpoint or provider
  version, prompt/rubric/protocol, preprocessing, decoding, environment and seed
  where supported. Record attempts, latency and usage/cost separately from quality.
- Cache by all behavior-changing inputs; resume atomically, retry transient errors
  within bounded policy, reject stale caches and account for permanent failures.
  Hosted nondeterminism/version drift must remain visible even with fixed decoding.

## Validation strategy

- Freeze protocol before final results. Develop prompts only on development
  data; pilot shortlisting follows predefined thresholds and preserves final isolation.
- Audit query/constraint semantics, audio hashes, duplicate groups, top-5 membership,
  short/empty rankings, missing audio and judge payload blinding.
- Validate schemas and exercise out-of-range/malformed responses, unsupported
  dimensions, corrupt files, unavailable credentials, rate limits, retries,
  interruption/resume and cache invalidation using targeted tests and real smoke runs.
- Run repeated judgments, reversed presentation, identical-audio pairs,
  mismatched query/audio and silence controls. Check metadata/verbosity shortcuts;
  a control's expected behavior and threshold must be declared before running it.
- Report repeatability, order sensitivity, control performance, abstentions/failures,
  coverage, latency and cost. Passing controls alone does not establish musical validity.
- Audit real human data, independent collection, matching and rubric comparability.
  Report human overlap/counts and uncertainty for agreement; disclose any reused
  pilot/calibration data. No available human data means no human-agreement claim.
- Analyze model-based pooled top-5 relevance separately from annotation compliance
  and human results. Pooled judgments do not support exhaustive Recall@k or claims
  about unjudged library items. Do not pool unlike caption/audio dimensions silently.
- Register measured commands, inputs, parameters and evidence in docs/experiments/;
  store analysis definitions in docs/evaluation/ and reusable contracts in docs/design/.
  Each owning task specifies required verification; no implementation checks ran here.

## Related memory

- [Confirmed scope](../context.md), [decisions](../decisions.md), [status](../status.md).
- [RM-001](RM-001-multimodal-retrieval.md), [TASK-014](../tasks/TASK-014-human-listening-interface.md),
  [listening query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py),
  [frozen automatic protocol](../../benchmarks/v1/protocol.md).
- [Evaluation index](../evaluation/index.md), [literature index](../literature/index.md),
  [experiment index](../experiments/index.md), [retrieval reproduction](../design/retrieval-reproduction-v1.md).
- Verified seed sources added 2026-11-06: [Qwen2-Audio](../literature/qwen2-audio.md)
  for local audio input; [Gemini audio documentation](../literature/gemini-audio-understanding.md)
  for hosted input; [CLAIR-A](../literature/clair-a.md) for text-caption judging;
  [AudioJudge](../literature/audiojudge.md) for judge methodology and bias controls.
  These source notes motivate TASK-015; they are neither an exhaustive survey nor
  validation of music-loop retrieval judgments. No judge has been adopted.

## Progress and next action

TASK-015–018 are implemented and verified in PRs #42–#45, open and unmerged.
TASK-019's three-family adapter acceptance is complete: [v1.1 local/caption](../experiments/2026-11-06-structured-judge-smoke.md)
and [v1.2 hosted](../experiments/2026-11-06-hosted-judge-v1.2.md) real development
checks, bounded failures, cache invalidation and resume. Optional Flamingo
limitations/exclusions remain explicit; no reliability claim follows.
Pilot judgments are now recorded in TASK-020; no final judgments or usable human agreement data exist.

The user requires one agent and one issue at a time. TASK-020's current frozen
pilot/selection deliverable is complete in [PR #47](https://github.com/valeesGB/MUSA/pull/47),
open and unmerged with prerequisite PRs #42–#46. [Measured evidence](../experiments/2026-11-06-judge-reliability-pilot.md)
records local/caption no-go and two fully attempted hosted configurations that
remain pending under resource-availability handling. The eligible shortlist is
empty; every exact receipt blocks final inference. This does not establish hosted
reliability or satisfy M4/final-study/human-agreement completion. No usable human
observations. Review the PR; any remediation requires a versioned change and fresh
full pilot. Stop before TASK-021; no final inference or new human collection ran.

## Planning verification — 2026-11-06

Checks passed against default-branch baseline `6913d82` in the isolated
`docs/rm-002-audio-language-judges` worktree:

- Unique sequential IDs across registries and files: RM-001/RM-002 and TASK-001–TASK-022.
- Exact requested acyclic dependency graph, eight matching local/issue acceptance
  checklists and deliverables, reciprocal tracker/task links, draft/todo states.
- GitHub readback of nine issues confirms open states, exact labels, eight task
  milestone assignments, an unassigned tracker milestone and no assignees.
- All five milestone titles, exit criteria, membership counts and open states
  match the plan; every milestone has `due_on=null`.
- All 355 local Markdown targets across the 20 changed documentation files
  resolve; RM-001's roadmap is unchanged; `git diff --check` passes.

Readback commands: `gh issue list --repo valeesGB/MUSA --state all --label
roadmap:rm-002 --limit 100 --json number,title,body,url,state,assignees,labels,milestone`
and `gh api 'repos/valeesGB/MUSA/milestones?state=all&per_page=100'`.
An ad hoc stdlib verifier run with `uv run --no-project /tmp/verify_rm002.py`
compared saved API responses with the records, registries and explicit dependency
graph. These temporary verification files are outside the repository.
No Python implementation or LaTeX changed; application tests and `make thesis`
were not needed for planning verification.
Planning verification supplies no implementation acceptance or musical-quality evidence.

## Change history

- 2026-11-06: Created draft RM-002, registered TASK-015–TASK-022 and organized the
  tracker/milestones at user request. Added verified seed source notes; all
  implementation criteria remain unchecked. RM-001's historical scope is preserved.

## Execution adopted — 2026-11-06

The follow-on user request authorizes execution, superseding the planning-only restriction above. Planning PR #40 is merged. TASK-015 source survey is complete; [matrix](../evaluation/judge-survey-v1.md). No paid hosted calls. Existing first-try human session is excluded by the user; completion still requires independent matched human evidence. Task-specific delivery links follow in owning records.

## Open-model follow-up — 2026-11-06

[TASK-023](../tasks/TASK-023-open-audio-judges.md), [issue #48](https://github.com/valeesGB/MUSA/issues/48),
is authorized after the empty pilot shortlist. Develop Qwen3-Omni Thinking first;
assess Step-Audio-R1 and the user-requested MOSS-Music, FIGMA and NVIDIA Audio
Flamingo sources. Require native development acceptance before a fresh unchanged-
threshold pilot. Preserve earlier outcomes. No TASK-021/final or human collection.

TASK-023 scoped development/source assessment is complete with explicit blockers; [experiment](../experiments/2026-11-06-open-audio-judges.md). No new profile reached pilot admission. The roadmap remains active and human agreement remains unsupported. Proposed versioned remediation is separate future work; TASK-021 remains gated.

Delivery: [PR #49](https://github.com/valeesGB/MUSA/pull/49), ready for review and unmerged against main; issue #48 remains open until merge. Unmerged PR #47/#42–#46 prerequisites are disclosed.

MOSS remediation update: user-authorized v1.5 fixes schema compliance, but the full
102-generation pilot is reliability no-go. TASK-023's extended deliverable is
complete; [evidence](../experiments/2026-11-06-moss-structured-judge.md). PR #49
remains ready/open/unmerged and issue #48 open. TASK-021 remains gated.

## Sequential Qwen / simpler-task follow-up — 2026-11-06

User authorized [TASK-024](../tasks/TASK-024-qwen-simple-judges.md), issue #50:
test Qwen3-Omni Instruct on the existing task first, then implement/test a separate
simpler single-audio relevance contract. Preserve negative results, require fresh
validation for the new target, and keep final inference and human collection off.

TASK-024 completes both stages in the user-requested order: full existing-task
Qwen no-go, then separate simpler diagnostics with stable labels but one failed
gate per model. [Evidence](../experiments/2026-11-07-simple-relevance.md); PR #51
ready/open/unmerged, issue #50 open until merge. No final inference or semantic
validity adoption; the roadmap remains active and TASK-021 remains gated.

## Operational default and preference benchmark — 2026-11-07

User-authorized [TASK-025](../tasks/TASK-025-moss-default-benchmark.md) makes the
simpler task/MOSS operational defaults, deploys one replica per GPU and compares
A/B/D over ten development/pilot queries. Preserve final quarantine and all
no-go/diagnostic evidence; model preference is exploratory. TASK-021 stays gated.

## TASK-025 delivery — 2026-11-07

[Default MOSS benchmark](../experiments/2026-11-07-moss-default-benchmark.md)
completes both GPU replicas and the exploratory A/B/D comparison; MOSS favors A.
Independent recount/resume verify all 101 presentations; 144 judging tests pass.
[PR #53](https://github.com/valeesGB/MUSA/pull/53) is ready, open/unmerged with
prerequisite PRs preserved. Prior failures and TASK-021/final gates remain.

## FIGMA retrieval comparison follow-up — 2026-11-07

User authorizes [TASK-026](../tasks/TASK-026-figma-retrieval.md), issue #54:
standalone FIGMA full-library retrieval compared with A/B/D using the same
non-final queries and default simpler MOSS assessment. Full extraction/retrieval and fresh MOSS comparison are complete: A 20/50,
D 12/50, B 7/50, FIGMA 5/50 strong labels; 133 valid presentations, 10/10 device
consistency, independent recount/resume and 28 tests. See the
[experiment](../experiments/2026-11-07-figma-retrieval.md). [PR #55](https://github.com/valeesGB/MUSA/pull/55) is ready, open/unmerged against main,
with #53 and its prerequisite chain disclosed. Issue #54 stays open until merge;
final inference and human collection remain excluded.
