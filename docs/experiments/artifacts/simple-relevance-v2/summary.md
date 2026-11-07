# Simpler relevance development diagnostics

Recorded development evidence. Diagnostic gates do not establish natural-loop semantic validity or authorize final inference. Constructed controls have mechanistic labels; real loops have no human reference labels.

| Check | Threshold | qwen3_omni_instruct | moss_music |
| --- | --- | --- | --- |
| corrupt_input | >= 1.0 | 2/2 (pass) | 2/2 (pass) |
| coverage | >= 0.9 | 12/12 (pass) | 12/12 (pass) |
| errors | <= 0.05 | 0/12 (pass) | 0/12 (pass) |
| identity | >= 0.9 | 10/10 (pass) | 10/10 (pass) |
| leakage | >= 1.0 | 20/20 (pass) | 20/20 (pass) |
| repeat | >= 0.9 | 10/10 (pass) | 10/10 (pass) |
| silence | >= 0.9 | 8/10 (fail) | 10/10 (pass) |
| synthetic_negative | >= 0.9 | 10/10 (pass) | 10/10 (pass) |
| synthetic_positive | >= 0.9 | 10/10 (pass) | 8/10 (fail) |

| Model | Decision | Generations | Errors | Insufficient real labels | Input / output tokens | Generation seconds | Format setup seconds | Model load seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3_omni_instruct | diagnostic-fail | 62 | 0 | 0 | 16904 / 1606 | 463.717 | 5.831 | 28.117 |
| moss_music | diagnostic-fail | 62 | 0 | 0 | 17678 / 2156 | 557.466 | 16.647 | 10.423 |

qwen3_omni_instruct real-loop label distribution: `{"no_match": 1, "strong_match": 11}`. Config `71a1d3b61877358c4caaac4d98c1ec2069fd6a465e1f5fc880d5ced4918707ff`; original plan `0c93711d73b9eb123cae3233d5b220e3156a242d29e98672e856cadd96401848`.


moss_music real-loop label distribution: `{"no_match": 7, "strong_match": 5}`. Config `7aa86db819b485faef80f730c2a35683f4e67dc3dbc164f1bbb2eb7a4c3803cd`; original plan `f4bbdf9632aa047a323ea55c329b12897fd6ea4c3d9cd8cd25bd838657bdf11e`.

Each model has 12 real development units across all five development queries; 10 repeats, 10 ID aliases, 10 silence trials and 20 crossed constructed controls produce 62 generations. Two corrupt-input fixtures and 20 metadata checks make no provider requests. No pairwise preference, production ratings or old-score conversion.

Local API charge is zero; total monetary cost is null because hardware/electricity are unmeasured. Latencies and token counts are observed values; interrupted unknown attempts are separate in JSON. No final inference, paid calls, excluded-session access or new human collection. Human observations zero, agreement null.
