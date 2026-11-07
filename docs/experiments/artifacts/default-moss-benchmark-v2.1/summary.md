# MOSS preference benchmark

Exploratory model-derived assessment, not human relevance accuracy. Default task: one clip, categorical semantic relevance. Two MOSS replicas, one per GPU. Final split quarantined.

Status: **complete-exploratory**. MOSS preference under the frozen rule: **A**.

| Configuration | Strong / fixed slots | Partial | No match | Insufficient | Unassessed | Unique query wins | Shared query wins |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 20/50 | 0 | 16 | 0 | 14 | 5 | 5 |
| B | 7/50 | 0 | 26 | 0 | 17 | 0 | 4 |
| D | 12/50 | 0 | 16 | 0 | 22 | 0 | 4 |

most strong matches across fixed ranked slots, then most partial matches; exact ties retained. Unassessed/excluded slots remain in fixed denominators; they are not labeled no-match. Unequal input availability can affect strong-match yield.

| Query | A strong/partial | B strong/partial | D strong/partial | Preferred |
| --- | --- | --- | --- | --- |
| listen-01 | 0/0 | 0/0 | 0/0 | A, B, D |
| listen-02 | 2/0 | 0/0 | 0/0 | A |
| listen-06 | 2/0 | 2/0 | 1/0 | A, B |
| listen-07 | 2/0 | 1/0 | 1/0 | A |
| listen-11 | 0/0 | 0/0 | 0/0 | A, B, D |
| listen-12 | 1/0 | 0/0 | 0/0 | A |
| listen-16 | 5/0 | 4/0 | 5/0 | A, D |
| listen-17 | 0/0 | 0/0 | 0/0 | A, B, D |
| listen-21 | 5/0 | 0/0 | 4/0 | A |
| listen-22 | 3/0 | 0/0 | 1/0 | A |

| Device | Terminal | Generations | Input / output tokens | Generation seconds | Format seconds | Load seconds | Peak VRAM bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cuda:0 | 53 | 53 | 18377 / 1928 | 508.799 | 16.233 | 11.083 | 18397383680 |
| cuda:1 | 48 | 48 | 16324 / 1738 | 453.572 | 16.232 | 10.973 | 18397383680 |

Cross-device label consistency: 10/10, required >= 0.9.
Ranked slots: 150; unique ordinary units: 91; planned generations including device controls: 101; missing 0, failed 0.

Preference concerns descriptive audible relevance only; exact BPM/key compliance remains a separate automatic evaluation. Per-device generation/load times are aggregate work, not parallel wall-clock duration. API charge zero; total monetary cost null (hardware/electricity unmeasured). Zero human observations, agreement null. Prior diagnostic failures are preserved. This is a user-selected operational default, not a validated judge go.
