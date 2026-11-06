# TASK-019: Implement local, hosted, and caption-based adapters with resumable execution

| Field | Value |
| --- | --- |
| ID | TASK-019 |
| Parent roadmap | [RM-002](../roadmaps/RM-002-audio-language-judges.md) |
| Status | done |
| Created | 2026-11-06 |
| Updated | 2026-11-06 |
| Dependencies | [TASK-018](TASK-018-judge-contracts.md) |
| GitHub issue | [#36](https://github.com/valeesGB/MUSA/issues/36) |
| GitHub tracker | [#31](https://github.com/valeesGB/MUSA/issues/31) |
| GitHub milestone | [M3: Judge execution](https://github.com/valeesGB/MUSA/milestone/8) |
| GitHub labels | `roadmap:rm-002`, `area:evaluation` |

## Objective

Implement the specified judge families and a resumable runner without starting the frozen retrieval study. Parent milestone: M3.

## Prerequisites and constraints

Dependencies: [TASK-018](TASK-018-judge-contracts.md). Follow the [confirmed scope](../context.md) and
[RM-002 requirements and proposed defaults](../roadmaps/RM-002-audio-language-judges.md).
All three family adapter gates pass: local/caption v1.1 and hosted v1.2.
See current acceptance evidence below; earlier blocked states are retained as history.
Use English queries, preserve the frozen retrieval baseline, and keep catalog
compliance separate from perceived relevance. Human agreement requires validated,
independent, matched observations; TASK-014 software completion does not establish
human-data availability. Keep credentials and private participant data out of Git.
Model revisions and protocol settings are frozen in TASK-015/016. No paid hosted calls are authorized.

## Implementation steps

1. Implement local direct-audio, hosted direct-audio and caption-generation-plus-text-judge adapters against TASK-018 contracts using TASK-015 candidates.
2. Add validated parsing, bounded retries/timeouts, usage accounting, explicit abstentions/errors and isolated optional environments.
3. Add manifest-bound caching, atomic persistence, interruption/resume and command-line run/export support.
4. Run synthetic/offline fault checks and bounded real smoke tests when the required models, credentials and budget are available.

## Deliverables

- Reusable adapters in src/, repeatable runner commands in scripts/, scoped dependency definitions and usage documentation.
- Behavioral tests and dated smoke/resume evidence with manifests and sanitized output examples.

## Acceptance criteria

- [x] At least one adapter for each of the local, hosted and caption-based families produces schema-valid judgments with complete provenance.
- [x] The runner resumes interrupted jobs without duplicate successful work and invalidates stale cache entries when bound inputs/settings change.
- [x] Malformed output, corrupt/missing audio, timeout, rate limit and unavailable credentials produce explicit bounded failure accounting.
- [x] Caption generation and text judgment retain separate model/prompt/input hashes and cache provenance.
- [x] Offline behavioral checks and bounded real smoke tests are recorded for every family; unavailable resources remain explicit blockers, not simulated acceptance.

## Verification evidence

[Hosted v1.2 acceptance](../experiments/2026-11-06-hosted-judge-v1.2.md): two real
strict pointwise/pairwise judgments with model-bound zero-charge evidence,
complete sanitized provenance and unchanged terminal resume; 63 targeted tests
pass. [V1.2 amendment](../evaluation/judge-protocol-v1.2.md) explicitly selects
3.5 Flash-Lite while preserving frozen 3.8 failures and all earlier bundles.
The prior project-wide user attestation is retained; no automated billing audit
is claimed. Together with local/caption evidence below, every criterion is met.


[Amended development smoke](../experiments/2026-11-06-structured-judge-smoke.md):
58 focused tests pass. All four real local/caption pointwise/pairwise requests
produce strict schema-valid judgments under versioned generation-time constraints;
one caption request explicitly abstains. Complete unmodified responses and exact
provenance are preserved. This resolves local/caption format acceptance only.

Initial [execution checks](../experiments/2026-11-06-judge-execution.md),
[local failures](../experiments/2026-11-06-local-judge-smoke.md) and
[caption failures](../experiments/2026-11-06-caption-adapter-smoke.md) remain as
historical evidence. V1 prompts/protocol were not rewritten: [v1.1 amendment](../evaluation/judge-protocol-v1.1.md)
requires a fresh pilot before any final judgment. The initial hosted access probe
had `unavailable_credentials` and zero attempts; v1.2 now resolves acceptance.

## Next action and limitations

PR #46 is ready for review, unmerged; keep issue #36 open until merge. No remaining
TASK-019 acceptance blocker. TASK-020 owns fresh reliability controls and exact
pilot configurations; no pilot/final run or musical-reliability claim is included.

Music Flamingo is excluded from the current shortlist due to malformed pointwise
output and unsupported pairwise input. Audio Flamingo's pointwise success is
retained, but it is excluded from pairwise and the full current pilot shortlist.
Three other registered candidates remain deferred. These optional candidates do
not replace the working Qwen local/caption adapters or block the three-family gate.
Any reconsideration requires a versioned development change. The caption case
that abstains pointwise yet rates an identity pair remains for TASK-020 controls.

## Related files and memory

- [Roadmap](../roadmaps/RM-002-audio-language-judges.md), [task registry](index.md), [decisions](../decisions.md).
- [Evaluation index](../evaluation/index.md), [source index](../literature/index.md).
- [Listening interface](TASK-014-human-listening-interface.md),
  [query suite](../../benchmarks/v1/listening_queries.json),
  [trial preparation](../../scripts/prepare_listening_trials.py).

## Change history

- 2026-11-06: Completed three-family acceptance with hosted v1.2; optional Flamingo exclusions documented. PR #46 ready for review, issue open.

- 2026-11-06: Registered planning task with unchecked acceptance; no evaluation implementation.

## Delivery

Branch `issue-36-judge-execution`; [PR #46](https://github.com/valeesGB/MUSA/pull/46) is open for review against main, unmerged. Issue #36 remains open.

## Historical expanded local test coverage — 2026-11-06

The user requested five additional local candidates in the
[self-hosted test matrix](../evaluation/judge-survey-v1.md#self-hosted-test-matrix-extension--2026-11-06):
Music Flamingo 2601, Audio Flamingo 3 (existing reserve), Qwen3-Omni Thinking,
Step-Audio-R1 and Nemotron 3 Nano Omni. All are pending runtime/development tests;
model revisions and access/runtime gaps are explicit. No weights downloaded or
new inference performed for registration. These rows do not satisfy the existing
hosted acceptance gap or replace the frozen protocol. TASK-020 owns reliability
controls after preparation and development acceptance.

## Historical hosted access update — 2026-11-06

The user confirmed Free tier and disabled billing for the configured project.
Private evidence is dated and explicitly attributed to that confirmation.
[Hosted development smoke](../experiments/2026-11-06-hosted-judge-smoke.md)
made three bounded attempts (503, 503, timeout), no judgment; 25 targeted tests
pass. TASK-019 remains blocked, PR #46 draft and unmerged. Earlier missing-key
observations above are historical; hosted acceptance is still unmet.

503 investigation: metadata access succeeds (200), original audio and minimal
text generation time out. See the [diagnostic follow-up](../experiments/2026-11-06-hosted-judge-smoke.md#503-investigation-follow-up).
Likely inference-service availability/slowness; exact 503 reason unknown because
original response bodies were not retained. No schema acceptance or model change.

Alternative-model diagnostics found Gemini 3.5 Flash-Lite working on one real
pointwise audio judgment; no production adoption. See [evidence](../experiments/2026-11-06-hosted-judge-smoke.md#alternative-model-diagnostics)
and [non-Google free/paid comparison](../evaluation/hosted-judge-alternatives.md).
Next option: version the replacement model/adapter and access evidence, then run
full hosted development acceptance; keep original failures and require a fresh
pilot. No paid calls authorized merely by researching paid models.

## Historical Flamingo development execution — 2026-11-06

Prepared Music Flamingo 2601 first, then Audio Flamingo 3, with immutable model
revisions, reviewed linked academic/research licenses, isolated locked uv runtime
and a [versioned development adapter](../design/judge-flamingo-development-v1.md).
[Measured checks](../experiments/2026-11-06-flamingo-development.md) preserve native
processor and grammar compatibility failures, raw outputs and unchanged terminal
resume. Music Flamingo fits on one A6000 but its pointwise JSON truncates at the
frozen output budget. Audio Flamingo 3 passes pointwise schema validation (14.454 s,
15.64 GiB peak allocated VRAM); both native processors reject two separate clips in one
conversation. Neither is adopted. Keep the frozen bundles, original Qwen evidence
and hosted failures unchanged. No pilot/final study or paid calls.

Next action: resolve or explicitly version any proposed format/input remediation
before further Flamingo acceptance; do not turn two pointwise scores into a
pairwise preference. Hosted acceptance remains separately unmet. TASK-020 owns
subsequent reliability controls. PR #46 remains draft/unmerged; issue #36 open.
