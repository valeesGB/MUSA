# Prompt-derived labels and descriptive coherence v1

## State

Implemented for TASK-038. Adopted descriptive policy; no calibrated thresholds.

## Updated

2026-11-09.

## Related records

[TASK-038](../tasks/TASK-038-prompt-coherence.md),
[observations](../experiments/2026-11-09-prompt-coherence.md),
[policy](../../benchmarks/generated-v1/prompt-coherence-policy-v1.json),
[timbre configuration](../../benchmarks/generated-v1/timbre-scoring-v1.json).

## Contract and boundaries

`musa-prompt-coherence-1` is a separate sidecar: one row per frozen attempt,
including failures and scheduled attempts. `labels` retains exact request prompt,
role, BPM, timbre and seconds with `prompt-derived` provenance. A missing prompt
is explicitly unavailable. Attempt/request record references, family, seed,
synthetic sample ID, original audio ID and SHA-256 retain identity, even for byte
duplicates. Missing audio has null audio identity/hash and unavailable checks.
No request value enters existing independent-label fields or validation receipts.
Key is `not_requested`. Existing acoustic diagnostics remain optional.

The command reuses the collection auditor and bundle validator for plan coverage,
portable paths, hashes, PCM and evidence joins. Reporting does not require the
older auditor's analysis-completeness gate: absent descriptors/predictions become
unavailable comparisons. No new acoustic extraction, annotation, classifier
training or label promotion occurs. Evidence IDs and checksummed references link
to source records rather than copying full histories. Every descriptor/prediction
comparison remains present; differing successful values produce `conflicting`,
not a silently selected latest record. Mixed available/failed histories remain
explicit as `available_with_unavailable_history`.

## Numerical semantics

Duration uses verified decoded frame count/sample rate. For duration (seconds)
and BPM, signed deviation is observed minus target; absolute deviation is its
absolute value; relative deviation is signed deviation divided by target (a
fraction). Tempo reports targets requested/2, requested and requested*2 separately;
no automatic octave correction or tolerance. Missing/failed BPM is unavailable.

Role keeps every existing score and original classifier status, null decision and
receipts. Requested competition rank is one plus the number of strictly greater
scores. Tied alternatives have exactly equal scores; margin is requested score
minus the strongest competitor. Negative margins and lower ranks remain evidence,
without relabeling. No numerical epsilon, calibrated probabilities or minimum
margin. These rules apply identically to timbre comparisons.

## Bounded timbre scoring

The exact eight English descriptions and complete pinned encoder settings were
written to `timbre-scoring-v1.json` before inference. Within each requested role,
only timbre wording changes; compare its two frozen alternatives. Use existing
CLAP preprocessing, normalized embeddings, float64 dot products, CPU, batch one
and seed 42. Encoder initialization enforces existing package/checkpoint/source
pins. Record runtime metadata and implementation/configuration hashes in
`musa-timbre-evidence-1`. Each audio score row binds attempt, sample, audio ID and
hash; import rejects duplicate/unknown attempts, mismatched joins/configuration,
invalid cosines and wrong alternative sets. Runtime failures retain concrete
reasons and unchecked coverage. Encoder/text initialization failure is recorded
as a global limitation by `--score-timbres`; omitted evidence says scoring not run.
No independently validated instrument classifier is implied. CLAP shares the
retrieval representation; this is bounded relative evidence.

## Aggregation and reproduction

JSON includes coverage and numerical summaries overall and by requested role,
BPM and timbre. Coverage counts attempt states. Numeric summaries use only fully
available, unambiguous attempts; conflicts and mixed failed histories are excluded
explicitly. Identical successful histories contribute once. Duration/BPM summarize
absolute deviations, role/timbre summarize margins and ranks. JSON retains signed,
relative and half/double results for every record. Markdown shows group coverage
and overall descriptive values. No overall musical-quality pass is emitted.

Reports bind manifest, plan, protocol, freeze, technical amendment/assessment,
policy, timbre configuration/evidence and implementation hashes. JSON/Markdown
have checksums; the verification command records byte replay and a digest of all
source file hashes. Large audio remains outside Git.

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python -m scripts.verify_prompt_coherence \
  --bundle data/generated/primary-v1 \
  --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt \
  --output docs/experiments/artifacts/prompt-coherence-v1
uv run python scripts/report_prompt_coherence.py \
  --bundle data/generated/primary-v1 \
  --timbre-evidence docs/experiments/artifacts/prompt-coherence-v1/timbre-evidence.json \
  --output docs/experiments/artifacts/prompt-coherence-v1
```

For a concrete initialization limitation, use the report command with
`--score-timbres --checkpoint ... --output /outside/bundle/timbre-evidence.json`,
then import that evidence using `--timbre-evidence`. The verification command
requires a working encoder so that its scoring claim cannot silently degrade.
