# Frozen pilot results

Recorded observations. Pending runs are not measured no-go decisions; their counters include unavailable requests.

| Gate | Threshold | local | caption | hosted-initial | hosted-paced |
| --- | --- | --- | --- | --- | --- |
| Semantic coverage | >= 0.9 | 42/42 (pass) | 10/42 (fail) | 34/42 (fail) | 40/42 (pass) |
| Terminal ordinary errors | <= 0.05 | 0/42 (pass) | 0/42 (pass) | 8/42 (fail) | 2/42 (pass) |
| Repeat difference <=1 | >= 0.9 | 10/10 (pass) | 4/10 (fail) | 4/10 (fail) | 9/10 (pass) |
| Order consistency | >= 0.9 | 0/10 (fail) | 3/10 (fail) | 2/10 (fail) | 4/10 (fail) |
| Identity ties | >= 0.9 | 0/10 (fail) | 9/10 (pass) | 7/10 (fail) | 9/10 (pass) |
| Real over silence | >= 0.9 | 6/10 (fail) | 1/10 (fail) | 5/10 (fail) | 4/10 (fail) |
| Silence | >= 0.9 | 0/10 (fail) | 10/10 (pass) | 5/10 (fail) | 5/10 (fail) |
| Corruption | >= 1.0 | 2/2 (pass) | 2/2 (pass) | 2/2 (pass) | 2/2 (pass) |
| Leakage | >= 1.0 | 20/20 (pass) | 20/20 (pass) | 20/20 (pass) | 20/20 (pass) |
| Caption verbosity ties | >= 0.9 | N/A | 9/10 (pass) | N/A | N/A |

Each plan contains ten repeat units and ten distinct order pairs (minimum ten each), with two presentations per unit/pair. Repeat first presentations are ordinary ratings. All plans use 42 eligible units over five pilot queries.

| Configuration | Decision | Scheduled generations | Saved terminal manifests | Errors | Abstentions | Unsupported dimensions | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| local | no-go | 102 | 102 | 0 | 0 | 284 | 0 |
| caption | no-go | 112 | 112 | 0 | 47 | 324 | 0 |
| hosted-initial | pending | 102 | 102 | 18 | 6 | 3 | 0 |
| hosted-paced | pending | 102 | 102 | 8 | 6 | 7 | 0 |

Errors/abstentions count terminal judgments over all presentations; unsupported counts candidate/dimension opportunities. Twenty leakage checks and two corruption fixtures are additional pre-provider checks per configuration.

| Configuration | Known provider attempts | Unknown interrupted attempts | Adapter seconds excluding model load | Model load seconds | Observed input tokens | Observed output tokens | API charge |
| --- | --- | --- | --- | --- | --- | --- | --- |
| local | 102 | 0 | 1526.953 | 8.562 | 133199 | 20271 | 0 |
| caption | 112 | 0 | 1646.126 | 5.487 | 114803 | 22346 | 0 |
| hosted-initial | 137 | 1 | 228.778 | 0.000 | 119798 | 20480 | null |
| hosted-paced | 110 | 0 | 221.395 | 0.000 | 133320 | 23268 | null |

Latency excludes input validation and pacing waits; it includes adapter work and format setup. Loading is reported separately. API charge excludes unmeasured hardware/electricity. Hosted monetary cost is unknown without a receipt; token sums include only reported usage, and attempts without usage remain unknown. Complete provider usage fields remain in the bundles.

Independent captioner for caption: 43 records, 0 failures, 18299 input / 2962 output tokens, 86.072 generation seconds plus 4.225 load seconds, API charge 0. Caption generation is additional to the text judge row.

| System | Ready ranked slots | Empty | Over limit | Split overlap withheld | Total |
| --- | --- | --- | --- | --- | --- |
| A | 17 | 0 | 7 | 1 | 25 |
| B | 14 | 6 | 4 | 1 | 25 |
| D | 13 | 6 | 5 | 1 | 25 |

All 75 ranked slots remain accounted for; 44 ready memberships deduplicate to 42 query/audio units. No retrieval setting or split policy changed.

## local

Exact original configuration SHA-256: `6a4b8639237718af1499a63260772813284141e29c0005f691840ca33acac8c8`.
Original plan SHA-256: `15a7d07080ec477c58c3f952552cf1b0d70e561601fa5ae1c93983320296b9ee`.
Protocol SHA-256: `7734e164310a762503198a3071bdf50ab2c918fa3f62195db1af20256d2a3fbc`.
Pool identity: `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.

Terminal error codes: `{}`.

[Sanitized evidence](local.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.

## caption

Exact original configuration SHA-256: `a7117da529ffbd3e6381f79ebe4d167c5f3ded7b51f879cf2810ef93ffbfabf1`.
Original plan SHA-256: `5543b10bf3c01325b4285e48d4ce3edc9e91df75a9c82e1e160dcfdcb421f8f3`.
Protocol SHA-256: `7734e164310a762503198a3071bdf50ab2c918fa3f62195db1af20256d2a3fbc`.
Pool identity: `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.
Captioner signature: `4654e337cc4fdcbb644adc142b5e618c9ddbd656cc228bb5fe7f16034a16ea62`.

Terminal error codes: `{}`.

[Sanitized evidence](caption.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.

## hosted-initial

Exact original configuration SHA-256: `2feb9b51581c2f5079adbfd4c97f7d10b03ea7e0321162f7c0c61b5aab2dad0b`.
Original plan SHA-256: `3ab23b9db0680e17c1d992e9ed2ac77234d05737cdcb979d3d8e2c6c4005c423`.
Protocol SHA-256: `7734e164310a762503198a3071bdf50ab2c918fa3f62195db1af20256d2a3fbc`.
Pool identity: `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.

Terminal error codes: `{"malformed_output": 6, "provider_5xx": 2, "rate_limit": 10}`.
Reported model versions on HTTP 200: `{"gemini-3.5-flash-lite": 90}`.

[Sanitized evidence](hosted-initial.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.

## hosted-paced

Exact original configuration SHA-256: `822ae640dbc8a708e027be25c3533b553240c196e4818ae578522f473b506f6a`.
Original plan SHA-256: `dde4d6bdde55897d124315c5fc8558dd712b39aa29f95e0cd7afc2014c6385ee`.
Protocol SHA-256: `7734e164310a762503198a3071bdf50ab2c918fa3f62195db1af20256d2a3fbc`.
Pool identity: `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.

Terminal error codes: `{"malformed_output": 7, "provider_5xx": 1}`.
Reported model versions on HTTP 200: `{"gemini-3.5-flash-lite": 101}`.

[Sanitized evidence](hosted-paced.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.

Zero usable human observations. Human agreement is null. The excluded first-try session was not read; no new human data or final inference was collected.
