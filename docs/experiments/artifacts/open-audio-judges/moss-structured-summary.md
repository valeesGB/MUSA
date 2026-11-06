# Frozen pilot results

Recorded observations. Pending runs are not measured no-go decisions; their counters include unavailable requests.

| Gate | Threshold | moss-structured-pilot |
| --- | --- | --- |
| Semantic coverage | >= 0.9 | 31/42 (fail) |
| Terminal ordinary errors | <= 0.05 | 0/42 (pass) |
| Repeat difference <=1 | >= 0.9 | 8/10 (fail) |
| Order consistency | >= 0.9 | 8/10 (fail) |
| Identity ties | >= 0.9 | 9/10 (pass) |
| Real over silence | >= 0.9 | 2/10 (fail) |
| Silence | >= 0.9 | 10/10 (pass) |
| Corruption | >= 1.0 | 2/2 (pass) |
| Leakage | >= 1.0 | 20/20 (pass) |
| Caption verbosity ties | N/A | N/A |

Each plan contains ten repeat units and ten distinct order pairs (minimum ten each), with two presentations per unit/pair. Repeat first presentations are ordinary ratings. All plans use 42 eligible units over five pilot queries.

| Configuration | Decision | Scheduled generations | Saved terminal manifests | Errors | Abstentions | Unsupported dimensions | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moss-structured-pilot | no-go | 102 | 102 | 0 | 20 | 176 | 0 |

Errors/abstentions count terminal judgments over all presentations; unsupported counts candidate/dimension opportunities. Twenty leakage checks and two corruption fixtures are additional pre-provider checks per configuration.

| Configuration | Known provider attempts | Unknown interrupted attempts | Adapter seconds excluding model load | Model load seconds | Observed input tokens | Observed output tokens | API charge |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moss-structured-pilot | 102 | 0 | 3052.522 | 10.316 | 114716 | 25280 | 0 |

Latency excludes input validation and pacing waits; it includes adapter work and format setup. Loading is reported separately. API charge excludes unmeasured hardware/electricity. Hosted monetary cost is unknown without a receipt; token sums include only reported usage, and attempts without usage remain unknown. Complete provider usage fields remain in the bundles.

| System | Ready ranked slots | Empty | Over limit | Split overlap withheld | Total |
| --- | --- | --- | --- | --- | --- |
| A | 17 | 0 | 7 | 1 | 25 |
| B | 14 | 6 | 4 | 1 | 25 |
| D | 13 | 6 | 5 | 1 | 25 |

All 75 ranked slots remain accounted for; 44 ready memberships deduplicate to 42 query/audio units. No retrieval setting or split policy changed.

## moss-structured-pilot

Exact original configuration SHA-256: `61def957b4d726c02d00593701a04a3f3a1bd36a498b12f607b98af0f26dde12`.
Original plan SHA-256: `3e5c1f427acdfc9f9084a3f4d0eab533e2d769dfbe47e458c529026e637a2a84`.
Protocol SHA-256: `1777052a6b98494adf721e6af3ef0ad57ec79972e1aa3e286f383878b44307db`.
Pool identity: `95e63883fc9cae0c2b335cd82341af35037b495beb1f4304162bf5b0e776f4cd`.

Terminal error codes: `{}`.

[Sanitized evidence](moss-structured-pilot.json) retains original file hashes and unmodified raw responses; it is not a final-inference authorization receipt.

Zero usable human observations. Human agreement is null. The excluded first-try session was not read; no new human data or final inference was collected.
