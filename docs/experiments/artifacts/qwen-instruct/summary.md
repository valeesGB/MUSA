# Frozen pilot results

Recorded observations. Pending runs are not measured no-go decisions; their counters include unavailable requests.

| Gate | Threshold | pilot |
| --- | --- | --- |
| Semantic coverage | >= 0.9 | 37/42 (fail) |
| Terminal ordinary errors | <= 0.05 | 0/42 (pass) |
| Repeat difference <=1 | >= 0.9 | 8/10 (fail) |
| Order consistency | >= 0.9 | 3/10 (fail) |
| Identity ties | >= 0.9 | 10/10 (pass) |
| Real over silence | >= 0.9 | 8/10 (fail) |
| Silence | >= 0.9 | 10/10 (pass) |
| Corruption | >= 1.0 | 2/2 (pass) |
| Leakage | >= 1.0 | 20/20 (pass) |
| Caption verbosity ties | N/A | N/A |

Each plan contains ten repeat units and ten distinct order pairs (minimum ten each), with two presentations per unit/pair. Repeat first presentations are ordinary ratings. All plans use 42 eligible units over five pilot queries.

| Configuration | Decision | Scheduled generations | Saved terminal manifests | Errors | Abstentions | Unsupported dimensions | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | no-go | 102 | 102 | 0 | 16 | 196 | 0 |

Errors/abstentions count terminal judgments over all presentations; unsupported counts candidate/dimension opportunities. Twenty leakage checks and two corruption fixtures are additional pre-provider checks per configuration.

| Configuration | Known provider attempts | Unknown interrupted attempts | Adapter seconds excluding model load | Model load seconds | Observed input tokens | Observed output tokens | API charge |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pilot | 102 | 0 | 2902.037 | 27.974 | 113210 | 20844 | 0 |

Latency excludes input validation and pacing waits; it includes adapter work and format setup. Loading is reported separately. API charge excludes unmeasured hardware/electricity. Hosted monetary cost is unknown without a receipt; token sums include only reported usage, and attempts without usage remain unknown. Complete provider usage fields remain in the bundles.

| System | Ready ranked slots | Empty | Over limit | Split overlap withheld | Total |
| --- | --- | --- | --- | --- | --- |
| A | 17 | 0 | 7 | 1 | 25 |
| B | 14 | 6 | 4 | 1 | 25 |
| D | 13 | 6 | 5 | 1 | 25 |

All 75 ranked slots remain accounted for; 44 ready memberships deduplicate to 42 query/audio units. No retrieval setting or split policy changed.

## pilot

Exact original configuration SHA-256: `39b085671499cd24caa6a05f8dd1a528679c3c3ec788f00530d8508f3364f650`.
Original plan SHA-256: `a6dea59cee0b440dc0554f8b7f22246520c657ec5e6d460e83f329efe889251a`.
Protocol SHA-256: `c1a49f110af0d99f84eb289d697da6e7b823a23cae86287c15f5f4b5b174e20a`.
Pool identity: `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.

Terminal error codes: `{}`.

[Sanitized evidence](pilot.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.

Zero usable human observations. Human agreement is null. The excluded first-try session was not read; no new human data or final inference was collected.
