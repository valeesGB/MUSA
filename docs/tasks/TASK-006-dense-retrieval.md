# TASK-006: Build resumable embedding extraction and exact dense retrieval

| Field | Value |
| --- | --- |
| ID | TASK-006 |
| Parent roadmap | [RM-001](../roadmaps/RM-001-multimodal-retrieval.md) |
| Status | done |
| Created | 2026-11-05 |
| Updated | 2026-11-05 |
| GitHub issue | [#6](https://github.com/valeesGB/MUSA/issues/6) |
| GitHub milestone | [RM-001 M3: Dense retrieval](https://github.com/valeesGB/MUSA/milestone/3) |
| GitHub labels | `roadmap:rm-001`, `area:embeddings`, `area:retrieval` |
| Dependencies | [TASK-005](TASK-005-clap-validation.md) |

## Objective

Build resumable embedding extraction and exact dense retrieval for RM-001 milestone 3.

## Prerequisites and constraints

Complete the linked dependencies before acceptance. RM-001 remains draft; its
technical defaults are proposals until adopted with documented rationale and evidence.
Use English-only structured queries, automatic-only evaluation and portable GPU
artifacts. Exclude LLM interpretation, reference audio, composition and REAPER.
Filter compliance does not establish annotation validity or perceived relevance.

## Implementation steps

1. Implement resumable extraction using the frozen encoder manifest.
2. Validate alignment, dimensions, hashes and import compatibility.
3. Implement exact cosine search and verify ranking, ties and resumed extraction.

## Deliverables

- Implement resumable extraction using the frozen encoder manifest.
- Validate alignment, dimensions, hashes and import compatibility.
- Implement exact cosine search and verify ranking, ties and resumed extraction.

## Acceptance criteria

- [x] Proxy embeddings align with ordered sample IDs and audio/config hashes, with explicit extraction failures.
- [x] Interrupted extraction resumes safely and rejects stale or incompatible artifacts.
- [x] Normalized cosine search over an exact in-memory matrix returns deterministic ranks, scores and valid paths.
- [x] Transferred artifacts validate and work locally with the compatible query encoder.

## Verification evidence

[Measured run](../experiments/2026-11-05-dense-retrieval.md): 134 tests pass;
7-row bounded interruption resumes with 393 computations and 7 cache hits;
final pass has 400 cache hits, zero failures and a validated 400×512 matrix.
Copied-bundle CPU vectors agree within 1.30385160446167e-07; repeated exact
search returns identical IDs/scores and valid paths. Tests reject stale config,
identity, tokenizer, changed audio and corrupt artifacts/cache entries.

[PR #20](https://github.com/valeesGB/MUSA/pull/20) is open for review against
`main`, unmerged, with `Closes #6`; issue #6 stays open until merge.

## Blockers and next action

- Blockers: none. TASK-005 encoder acceptance is complete.
- Next action: review linked PR, then integrate dense candidates with TASK-008.

## Related files and memory

- [Design index](../design/index.md), [dataset index](../datasets/index.md),
  [evaluation index](../evaluation/index.md), [experiments](../experiments/index.md).
- [Context](../context.md) and [decisions](../decisions.md).

## Change history

- 2026-11-05: Created during RM-001 issue decomposition; implementation not started.

## Resolution plan — 2026-11-05

1. Reuse frozen CLAP and v1 manifests; save a portable authoritative sample envelope.
2. Cache each verified audio-byte/configuration pair atomically; bind resume state to
   ordered samples, exact config and tokenizer, reject stale/corrupt entries, retry failures.
3. Export successful vectors in input order plus explicit failures; validate bundles
   on import, including norms, dimensions and encoder compatibility prompts.
4. Implement exact cosine ranking with canonical-ID ties and validated audio paths.
5. Test interruption, failure retry, incompatible/corrupt artifacts, ties and subsets;
   extract all 400 real proxy loops on cuda:0, resume, copy and query on CPU.
6. Record measured evidence, update memory, commit/push and open linked PR.
