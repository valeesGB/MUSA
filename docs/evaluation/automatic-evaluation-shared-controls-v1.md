# RM-004 shared diagnostic controls

Approved 2026-11-18 before controlled scoring. This amendment changes only
the split assignment of silence, sustained sine, DC and boundary step in the
[frozen protocol](automatic-evaluation-protocol-v1.md).

Keep both planned edge fixture IDs, recipes, formats and expected provenance.
Render the A and B instances and require exact WAV hash equality within each
pair. Give each pair one canonical shared diagnostic identity, with both
planned IDs as aliases. Score the canonical WAV once per applicable method
and condition. The shared stratum has neither development nor held-out
membership and is excluded from their metrics and uncertainty intervals.
Every other fixture inherits its original split. Any other cross-split digest
collision still prevents controlled scoring. Thus the 24 planned edge IDs
represent 20 unique audio identities.
