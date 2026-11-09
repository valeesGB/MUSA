# Blinded generated-audio listening package v1

## State

Implemented and prepared for TASK-035; package integrity verified. No responses
were acquired. Listener/resource approval remains unconfirmed and TASK-037 owns
acquisition and validation.

## Updated

2026-11-09.

## Related records

[TASK-035](../tasks/TASK-035-listening-preparation.md),
[frozen protocol](../evaluation/generated-audio-protocol-v1.md),
[collection audit](../experiments/2026-11-09-generated-collection.md),
[analysis importer](generated-analysis-v1.md).

## Package contract

The CLI exports all usable originals as byte-identical WAV files with randomized
opaque IDs and shuffled presentation order. Census inclusion probability is 1;
failures and requested-condition counts remain in a private analysis receipt.
Before copying it validates the checksummed collection archive, manifest, records,
original audio hashes and decoded PCM. Existing destinations are never overwritten.
The listener directory contains only audio, empty response JSON templates,
instructions and opaque presentation order. Source identities, requested values,
prompts, model details, scores and predictions remain in the analysis directory.
The random seed and source mapping are private local artifacts and must not be sent
to listeners.

Response v1 asks for explicit present/absent/unknown values for each of bass,
drums, keys and lead, plus a separate function state/description. It separates role
from instrument identity, and supports multiple roles, ambiguity, out-of-taxonomy,
unknown, uncertain tempo and unknown/ambiguous key. An unselected role has no
implicit meaning. Original response bytes are copied into bundle resources with a
checksum index; converted records pass through the existing generated Annotation
contract and review importer. Disagreements remain observations; no accepted review
is created by conversion.

The versioned JSON Schemas are [package](../../schemas/generated-listening-package-v1.json),
[response](../../schemas/generated-listening-response-v1.json) and
[converted annotation record](../../schemas/generated-annotation-record-v1.json).
Cross-field rules (complete role presence, state/value consistency, census joins
and checksums) are additionally enforced by the Python validators.

Conversion refuses unless an addendum is marked approved and supplies listener
competence, ratings per item, adjudication/review responsibility and budget. The
starter [resource addendum](../templates/annotation-resource-addendum.json) is
unapproved. Its fields and approval are administrative evidence, not something the
package can independently establish. Synthetic fixtures can exercise the gate;
real conversion belongs to TASK-037 after resource review.

## Commands

```sh
uv run musa-generated-listening export \
  --bundle data/generated/primary-v1 \
  --snapshot-receipt docs/experiments/artifacts/generated-collection-v1/snapshot.json \
  --audit docs/experiments/artifacts/generated-collection-v1/audit.json \
  --output output/generated-listening-v1 --seed 20261109
uv run musa-generated-listening verify output/generated-listening-v1
```

Keep `output/generated-listening-v1/analysis` private. Its IDs, seed and map are
required for reproducible response conversion. Do not commit acquired responses or
private participant information. See the dated [verification note](../experiments/2026-11-09-listening-preparation.md)
for measured package evidence and synthetic-only conversion checks.
