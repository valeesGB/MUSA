# Generated original analysis and label transitions v1

## State

Implemented for TASK-031; software and five-clip diagnostic verification only.
Independent acquisition and classifier validation remain TASK-035/037.

## Updated

2026-11-09.

## Related records

[TASK-031](../tasks/TASK-031-audio-screening.md),
[record-bundle contracts](generated-contracts-v1.md),
[verification](../experiments/2026-11-09-generated-analysis.md).

## Processing and replay

`musa.generated.analysis.process` loads the validated record bundle under the
existing exclusive writer lock. It analyzes usable original audio only, preserving
all 48 attempts, requests, failed outcomes and existing audio. No synthetic sample
is converted to an FSLD Sample or given a catalog membership. Original SHA-256 is
verified before every cache read; extraction hashes and decodes the same snapshot.

Acoustic configuration and computation reuse `musa.retrieval.acoustics` directly.
Measurements retain individual failure reasons, provenance, estimated BPM, chroma,
LFER, centroid in Hz and linear RMS. Chroma establishes no key. CLAP waveform
preparation and RoleScorer are reused directly; predictions retain four cosine
scores, unconditional abstention, unsupported key, absent native instrument
scores and null reference/generated validation receipts.

Numerical cache keys bind audio SHA-256 and the complete producer configuration:
acoustic settings/dependencies, role descriptions/encoder/preprocessing, runtime
metadata, implementation hash and transition policy hash. Cache payloads contain
no synthetic identities and include a checksum. Corrupt entries are recomputed;
failures are retried on processing replay. Duplicate bytes share numerical work
while descriptor/prediction records retain each sample/audio identity. Failed
acoustic fields retain successful siblings in the emitted descriptor record.

Provenance configuration and policy become immutable bundle objects. Evidence
records use deterministic content-derived IDs. Each original publishes a complete
candidate graph with the existing atomic manifest commit; interruption leaves the
previous snapshot readable, and replay reuses completed cache outputs. Old records
remain accessible. An identical replay does not add records or label versions.

## Label policy and independent imports

The packaged `src/musa/generated/label-policy-v1.json` is the frozen v1 policy;
its checksum is recorded in the verification artifact and each label's policy
reference. Changes require a separately adopted policy version. Seven latest
labels are explicit per original. Successful acoustic fields become measurements,
failed fields carry errors, and role/key/instrument remain unresolved. No silver
promotion or decision threshold is introduced. Estimated BPM remains in the
descriptor even when an independent annotation establishes a distinct BPM label.

Imports accept only Annotation and Review records. Referenced resources must be
copied under the bundle root before import and match their FileReference checksums;
paths and joins obey the existing portable bundle contract. Resource verification
is software integrity, not evidence of observer competence or resource approval.
Use acquisition only after TASK-035/037's resource addendum requirements are met.
No annotation is acquired by this task.

For an accepted review, every cited observation for a field must be known and agree
on the scalar value. Then the field becomes independent and evaluation eligible.
Disagreement or uncertain/rejected review produces an unresolved field retaining
all cited evidence. Review order in an import array is explicit adjudication order.
Existing record IDs cannot change; an identical imported review is a no-op even
when replayed after later evidence. Importing another review appends a consecutive
label version; earlier observations, reviews and decisions remain intact.
Processing preserves independent labels and updates automatic fields when their
value, state, provenance, policy or evidence changes. Unsupported fields with
unchanged evidence gain no extra version. Semantic attempt disposition is separate
from these field decisions and is not assigned by the analysis CLI.

## Commands

From the repository root with the pinned CLAP environment:

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 uv run python scripts/analyze_generated.py process /path/to/copied-bundle --cache /path/to/cache --checkpoint data/models/clap/music_audioset_epoch_15_esc_90.14.pt --device cpu
uv run python scripts/analyze_generated.py import-reviews /path/to/copied-bundle /path/to/annotation-review-array.json
```

Optional `--encoder-configuration` accepts the existing exact frozen encoder JSON;
ClapEncoder rejects incompatible settings. Imports use JSON arrays of existing
record schemas, with bundle-relative checksummed addendum and review policy paths.
Large audio, caches and local bundles remain outside Git. Production retrieval and
TASK-032's primary collection are unchanged.
