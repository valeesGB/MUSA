# FIGMA versus A/B/D: exploratory MOSS relevance

Status: **complete-exploratory**. Preference: **A**.

Fresh labels for all systems under union split ownership; original A/B/D evidence is unchanged. Model-derived semantic labels, not human accuracy or exact BPM/key compliance.

| System | Strong / 50 | Partial | No match | Insufficient | Unassessed | Assessed | Strong / assessed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 20/50 | 0 | 16 | 0 | 14 | 36 | 0.556 |
| B | 7/50 | 0 | 26 | 0 | 17 | 33 | 0.212 |
| D | 12/50 | 0 | 16 | 0 | 22 | 28 | 0.429 |
| FIGMA | 5/50 | 0 | 28 | 0 | 17 | 33 | 0.152 |

Preference: total strong-match yield, then partial-match yield; exact ties retained. Unassessed slots remain in the denominator. Unequal coverage affects yield.

| Query | A strong/partial/assessed | B strong/partial/assessed | D strong/partial/assessed | FIGMA strong/partial/assessed | Preferred |
| --- | --- | --- | --- | --- | --- |
| listen-01 | 0/0/5 | 0/0/5 | 0/0/5 | 0/0/4 | A, B, D, FIGMA |
| listen-02 | 2/0/2 | 0/0/0 | 0/0/0 | 1/0/3 | A |
| listen-06 | 2/0/2 | 2/0/5 | 1/0/1 | 0/0/3 | A, B |
| listen-07 | 2/0/4 | 1/0/3 | 1/0/3 | 0/0/1 | A |
| listen-11 | 0/0/2 | 0/0/0 | 0/0/0 | 0/0/4 | A, B, D, FIGMA |
| listen-12 | 1/0/4 | 0/0/1 | 0/0/1 | 0/0/0 | A |
| listen-16 | 5/0/5 | 4/0/4 | 5/0/5 | 0/0/5 | A, D |
| listen-17 | 0/0/3 | 0/0/5 | 0/0/4 | 0/0/4 | A, B, D, FIGMA |
| listen-21 | 5/0/5 | 0/0/5 | 4/0/4 | 4/0/4 | A |
| listen-22 | 3/0/4 | 0/0/5 | 1/0/5 | 0/0/5 | A |

| System | Ready | Empty | Input limit | Split overlap | Missing/corrupt |
| --- | --- | --- | --- | --- | --- |
| A | 36 | 0 | 13 | 1 | 0 |
| B | 33 | 11 | 5 | 1 | 0 |
| D | 28 | 11 | 9 | 2 | 0 |
| FIGMA | 33 | 0 | 16 | 1 | 0 |

Cross-device consistency: 10/10 (required >=9). Fresh valid labels including controls: 133; reused labels: 0. Missing 0; failed 0.

| Device | Generations | Generation seconds | Load seconds | Format seconds | Input tokens | Output tokens | Peak VRAM bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cuda:0 | 64 | 595.619 | 11.192 | 17.062 | 22545 | 2288 | 18411665408 |
| cuda:1 | 69 | 629.422 | 11.246 | 17.419 | 25035 | 2440 | 18410588160 |

Device times are aggregate work; deployment wall time is recorded separately. API charge zero; hardware/electricity costs unmeasured. Prior MOSS diagnostic failures remain unchanged. No final inference or human data; TASK-021 remains gated.
