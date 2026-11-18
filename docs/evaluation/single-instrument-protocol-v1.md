# Single-instrument pilot protocol v1

## State

Candidate freeze for approval. No pilot audio or scores have been produced.

## Updated

2026-11-18.

## Inputs and generation

[Versioned inputs](../../benchmarks/single-instrument-v1/) define the settings,
96 ordered attempts and 12 held-out queries. The receipt binds their bytes, this
protocol and the generation and CLAP pins. The four instruments are piano,
acoustic drum kit, electric bass and acoustic guitar. Each instrument gets the
same eight development and 16 held-out seeds. Process development first. Both
splits use the approved one-instrument template with no extra prompt constraints.

Reuse the pinned [generation runtime](../design/audio-generation-v1.md) and its
upstream guidance, decoding and truncation defaults. Request ten seconds, eight
steps and batch size one. Preserve the returned PCM as FLOAT WAV. Record actual
format, duration, hashes and terminal states for every attempt. Allow at most 96
calls, one RTX A6000, three hours for generation, two hours for retrieval and
5 GiB of new local artifacts. Stop before starting additional work when a cap is
reached and record the disposition. Never allocate replacement seeds.

Before inference, verify the local snapshot against the published identity
manifest and execute the existing adapter preflight. On 2026-11-18, the pinned
snapshot directory and CLAP weights were present locally, the CLAP checkpoint
SHA-256 matched, the generation environment imported Python 3.12.14, torch
2.7.1+cu126 and Flash Attention 2.8.3 with CUDA available, and the workstation
reported two A6000s with at least 48,014 MiB free each and 847 GiB free on disk.
The full adapter preflight also passed offline on one A6000, including the
Flash Attention kernel and verification of all 17 pinned snapshot files.
Prior access and license
review are documented in the [generation evidence](../experiments/2026-11-09-audio-generation.md).
Keep generated audio and snapshots in local storage.

## Independent assessment gate

The [archived reference inventory](https://github.com/valeesGB/MUSA/blob/archive/rm-004-2026-11-18/docs/evaluation/automatic-reference-inventory-v1.md)
records OpenMIC's per-track licensing and instrument tags, IRMAS's missing
bass/percussion coverage, and the limited local MedleyDB audio. FSLD annotations
principally cover roles. None of the reviewed evidence supplies an eligible
manifest covering the four exact targets, with verified source-level labels,
per-item rights, composition/source-disjoint development and held-out groups,
and both mixtures and out-of-set controls. Broad instrument tags are
insufficient to establish the acoustic/electric qualifiers.

The v1 gate fails at reference eligibility for all four classes. Freeze
`unsupported` for assessor-supported relevance, with no checkpoint or
thresholds selected. Report unavailable precision and recall for assessor
validation and zero judged-result coverage on any retrieved clips. No
assessor inference or label promotion is authorized by this protocol. Reopening
the assessor gate requires independently eligible controls and a prospective
protocol revision before scoring.

## Retrieval and reporting

Reconcile generation yield by instrument and split. Hash every usable WAV and
its decoded PCM with format information. Preserve all usable clips, including
same-split duplicates. Quarantine evaluation if identical audio or known derived
variants cross splits. Publish the collision inventory before any scoring.

Use the pinned [CLAP settings](../design/clap-candidate-v1.md) and cosine
similarity of normalized vectors. Give CLAP only WAV bytes for candidate audio
and the literal query phrase for text. Exclude prompts, instrument targets,
paths and filenames from encoder inputs. Keep the external join from opaque
candidate identity to audio hash and prompt target. Rank every usable held-out
clip, with ties broken by candidate ID in ascending order. For the metadata
baseline rank exact instrument matches first, then sort by candidate ID within
each group. For the random baseline sort by the SHA-256 digest of the UTF-8
string `42:{query_id}:{candidate_id}`, then candidate ID.

Compute prompt-target precision@5 as matching clips divided by five and
recall@5 as matching clips divided by usable held-out clips with the target.
If fewer than five usable clips exist, count empty slots as misses and report
the returned count. Zero relevant clips makes recall undefined. Average query
variants within each instrument, then weight instruments equally for macro
metrics. Report defined query and class counts for every aggregate. Alongside
prompt-target scores report known matches, known nonmatches and unknowns for
the original results. With the assessor unsupported, all returned clips are
unknown. The precision bounds run from zero to returned count divided by five.
Report no accuracy claims about the actual instruments in generated audio.

Save exact commands, split and artifact hashes, per-query full ranks and metric
denominators. Recompute the report from saved ranks without model inference.

## Related records

[RM-005](../roadmaps/RM-005-single-instrument-generated-retrieval.md) and
[TASK-046](../tasks/TASK-046-single-instrument-protocol.md).
